# Replaying the LIV scope checks

[Proposed scope](../campaign54_plan.md) · [Shared experiment](../campaign54_bridge.md) · [Error bounds](../campaign54_stability.md) · [Interactive example](../campaign54_bridge.html) · [Counted cuts](../campaign54_centroid.md) · [Digits](../campaign54_digits.md) · [Hodge](../campaign54_hodge.md) · [Archived results](../../artifacts/campaign54_pilot)

The initial seven checks assess three supplied notes against the completed LIII baseline `0256cac`. They are pre-campaign results. No later PRIMEGAME segment or fresh phylogeny treatment was scored. The additions to the proposed register are `primegame` and `hodge`. All 52 inherited assignments remain. Carry unrun extensions, unavailable inputs and changes of domain into the [closing disclosure](../AGENTS.md#permanent-end-of-campaign-disclosure) when LIV is executed.

During a later pause the [arithmetic cohomology assessment](../campaign54_cohomology.md) added a separate pilot, `descent`. Run `python -B -m composition.liv_pilot --only descent` to check its [archive](../../artifacts/campaign54_pilot/descent.json). Run `python -B -m unittest -q test_descent_pilot` for independent controls, including mixed characteristic and the entire decision tree. It uses no held campaign outcomes. The [adopted addendum](../campaign54_plan.md#singular-arithmetic-geometry-and-rdic-descent) keeps all 54 assignments and adds `singular-descent`.

The [geometric compression assessment](../campaign54_compression.md) adds three separate calibration checks during the next pause. On resumption LIV adopted [`geometric-compression`](../campaign54_plan.md#geometric-compression) as its 56th line. The assessment scored no held-out file. Open the [two interactive examples](../campaign54_compression.html) locally to inspect every destination on the 32-position board or to emit and verify a short file. The handoff `/tmp/geometric_compression.md` had SHA-256 `cc4631ff2d3e768fbe5e95d165f4725fd53aefb0f2a9b279b6f56a8321c9ae7f`. All definitions required by the replay are in the repository.

~~~sh
python -B -m composition.liv_pilot --only bytebook
python -B -m composition.liv_pilot --only shells
python -B -m composition.liv_pilot --only frames
python -B -m unittest -q test_geometric_pilot
~~~

A [follow-up on moving spiral centres](../campaign54_flows.md) adds two panels on given label lists, with a separate [puncture theorem](../campaign54_punctures.md). The [interactive viewer](../campaign54_flows.html) runs locally. In the fourth view, remove a dot to see an actual collision if one occurs. In the fifth, inspect every ambiguous gap pattern and the first label beyond the 32-site board. The [tests](../../test_flow_pilot.py) independently walk square sides, compare Fourier samples, multiply the Hermitian matrices, compute signed word coefficients and repeat the nine-step comparison with vertical cuts through a different set of face interiors.

~~~sh
python -B -m composition.liv_pilot --only flows
python -B -m composition.liv_pilot --only punctures
python -B -m unittest -q test_flow_pilot
~~~

The [independent tests](../../test_geometric_pilot.py) recover the price of every two-byte block by width class, count maximizing interval unions, walk the spiral, verify cliques and codes, inspect every checkpoint transition, try hostile files and compare the unpruned delayed decisions. The default driver replays all five geometry archives. The shell enumeration compiles a C++20 program in a temporary directory.

At repository root use Python 3.11 or later with assertions on, plus `g++` with C++20. No scientific package is required for these checks.

~~~sh
python -B -m composition.liv_pilot
python -B -m unittest -q test_liv_pilot
python -B -m composition.frontier
~~~

By default the driver compares deterministic JSON with the archive. To isolate one result use `--only chronology` or another row name below. To write a fresh replay use `--out /tmp/liv-replay`. To repeat the optional Theory 347 comparison supply the local project snapshot.

~~~sh
python -B -m composition.liv_pilot --only cm --sibling "$HOME/poly_complex/poly_complex"
(cd "$HOME/poly_complex/poly_complex" && PYTHONPATH=. python -B -m unittest discover -s tests -p test_theory347_hodge.py -q)
~~~

| Check | What is actually verified |
| --- | --- |
| [bridge](bridge.py) | Physical offset identities, joint price certificates and the adaptive code lower bound. [Incidence elimination](inverse.py) checks the inverses and every series coefficient through six pairs. [Triangular expansion](ballot.cpp) compares all Dyck inverse rows with permutation counts through nine. |
| [centers](centers.py) | Complete parity cylinders through length 12, every split, the four-start checkpoint example and all 2,300 normalized S32 triples |
| [chronology](chronology.py) | Two encodings of the first 4,096 transitions, equality of all enabled sets, window classes, clipping, priority, overlap and the joint obstruction |
| [edits](edits.py) | The exact projected edit prices and original signed residuals of the relevant endpoints on the supplied 32 records |
| [codes](codes.py) | Uniform lower bound and all winners by [deletion enumeration](supplement.cpp) and [independent LCS calculation](independent.cpp), actual word costs, position and colour controls and the two hidden priors |
| [cycles](cycles.py) | Primitive products, every coefficient of each pairing through six pairs, integer arithmetic at the three declared loop values, edge actions and sweep tests through nine pairs |
| [cm](cm.py) | Integral product representatives and dual probes through six pairs of factors, explicit rank-two section and projection |
| [bytebook](bytebook.py) | The fixed 6,544-entry forward dictionary, eight complete two-byte payloads, a prefix-capacity bound with matching files and nearest-price disagreements |
| [shells](shells.py) | Centre-dependent alphabets, [all one-bit disclosures](shells.cpp), optimal read costs and exact names for five radii |
| [frames](frames.py) | Directed checkpoints, record changes on all 18,278 short inputs, emitted bytes, a constant price cutoff and a repeating obstruction to bounded commitment |
| [flows](flows.py) | All 5,984 triples, antipodal decoding, powers of switch schedules, exact winding menus, equal-flow words and ordered matrix traces |
| [punctures](punctures.py) | Complete word, winding and exterior coefficient counts on 6, 90, 1,680 and 34,650 walks, missing-site witnesses, two-point tests and ordered series through five recursion levels |
| [theory347](../../artifacts/campaign54_pilot/theory347.json) | Optional comparison with the pinned exact source for both target classes and the surface. The source's separate twelve tests also passed. |

The default run does not label the optional comparison as verified. The executable formulas test finite consequences. The accompanying notes give the deductions for arbitrary lengths, ranks and numbers of factors.

Open the [six-label figure](../campaign54_bridge.html) locally to vary the reading order, starting point, signed matching and prior strength. The first matching and One swap at $t=0.75$ give the offset gap $6/5$. The third matching at $t=0.50$ gives mean supplements $1.45$, $1.5$ and $1.475$ from the full message, modulo nine and modulo fifteen. The figure reconstructs its own channel and independent classes. It uses no network services. Firefox checks covered all 720 orders, the five matchings at 20 strengths, both signs and five viewport widths from 320 to 1120 pixels.

## Inputs and evidence boundary

The following SHA-256 digests identify the temporary handoffs and supplied images. Their contents are not required at runtime.

~~~text
88c719883d96b641c074c14c697981d61d0046e500453056a0434a17db7ebf4e  /tmp/jones-primegame-collatz-centroid.md
2330db9c9df9071fdaa39421e7f43400b82623d55af0318ba89e1d4e68379c94  /tmp/digits-geometry.md
0e6dfb04d46cb4abeb3be971bf61764d17108ab936ebe4bedd8469ade1e74c71  /tmp/hodge-unification.md
dcdd4f0f12c75b5b948dab737f3cfbfba490b3fa769a150b7340849f7b1e8cfb  /tmp/codex-clipboard-kxVz4I.jpg
479ffc8366e4e314bd1155046f9df958c34d7527eb94f58a4a5130bc8f784ea9  /tmp/codex-clipboard-wKhP9Q.jpg
~~~

* The [published fraction order](https://gwern.net/doc/cs/computable/1987-conway.pdf#page=1) and the two supplied pages of PINGYOU LTD are source material. The full digits manuscript was unavailable. The [Onweller record](https://zenodo.org/records/25580159) returned the 23 December 2026 deposit. The PDF and TeX matched the deposit checksums `861e646a788003463e8ef74abdabe743` and `83483752f0c00cdc463bc5e3fe26d378` respectively. Chapter 3 is the subject of the comparison.
* The [sibling tree project](../../../ogi-phylo/publication/U35.md) was read at `3f1b14730b6909cc9d37c6e7c81115c5a5f8d49b` and then `b9dcf630e96b44b194ba8a58cd70dac2f7636751`. U32, U33, S32-intersections, S33-positive and the two U32 chart modules were clean at first inspection and unchanged between those commits. The sibling working tree had unrelated changes. U34, U35 and S35 here refer to the committed files in the second revision. Performance figures are attributed to the respective reports. This assessment reconstructed the small S32 control independently.
* The subsequent [A36 proposal](../../../ogi-phylo/publication/strassen-A36.md) was read at `e4cc11d5a978e2ba10f035b0673473d4c05b00a2`. The historical [six-pilot archive](../../../ogi-phylo-results/larch3-strassen-lii-liii.GVnB0owo/README.md) passed its `verify.sh --panels` replay, including the 18 selected tests, seven pinned Strassen panels and historical centroid comparison. The manifest has SHA-256 `b7264b89638f3bd42b66936e761754e2c1f376b30b1dbe236e86d015cd06768c`. This does not open a new A36 trial.
* The Theory 347 checker was read from the separate `~/poly_complex/poly_complex` snapshot. Its SHA-256 is fixed in [cm.py](cm.py). The [440–442 evidence manifests](../../../../poly_complex/poly_complex/evidence/Theory442-work-44202-v1.json) list 25 distinct octic, moving and associated review files in the selected evidence entries. No matching bytes were found by size and SHA-256 in that snapshot, the local Git checkout of `poly_complex`, the project cache, `~/tmp` or `~/github/public`. The named directories were absent from the source tar listing and the available checkout history. The indexed [442 manuscript](../../../../poly_complex/poly_complex/evidence/Theory442-work-44202-v1.json) has expected SHA-256 `97ca48013b1aa746cc5a8f58128c9d0c5fd19234a386cbc49b0d5ee79e6e5556`. Reports and earlier feedback cannot replace the actual receiver. Verify the manifests before using any later copy. The external projects were left untouched.
