# What was verified

[Review](../../campaign57_gln.md) · [Mathematical comparison](coverage.md) · [Paths through the actual terms](paths.md) · [Reproduction](reproduce.md)

There are four evidence levels here. Checking an import is weaker than reading a proof term. Reading a term is weaker than checking it in a kernel. A checked proof still has exactly the meaning of its definitions. A name such as `IsCover`, `Arthur` or `RiemannHypothesis` needs to be expanded before transporting a result.

## Source and public record

The working copy of [constantterm/gln](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/README.md) is at `9924a353b78b2920c20fdf585ae0e302d6206451`. Its parent `2e2c0bfdd88ec0fd0bc137d3b503558aeb2d7474` is the commit identified by [Andrew Sutherland's independent verification record](https://math.mit.edu/~drew/gln/). The only change in this commit is the addition of the README. No code change was made to the clone or either historical project. The statements and comparison target are the clone's [Challenge.lean](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37621-L37775) and [comparator.json](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/comparator.json). See also the [license](GLN-LICENSE.txt).

The [source census](../../../artifacts/campaign57_pilot/gln_sources.json) checked the declared project, pinned packages, local import closure, header text, the published hashes of the challenge and config, and the contexts of all five [deletions from the earlier archive](https://math.mit.edu/~drew/gln/record/build-gln3/final/patch/patch.diff). One documentation command and four guarded axiom-printing commands are already absent from this clone. That accounts for the difference between 18,164,373 and 18,164,368 solution lines. [The record](https://math.mit.edu/~drew/gln/) also describes diagnostic panics during the external build. The independent rechecks consume an export of terms. They do not certify every tactic, diagnostic, source edit or build environment.

Starting from [`Results.All`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/All.lean) reaches **129,496 solution files**, plus external import names under Mathlib (1,953) and Lean (2). The project uses Lean 4.34.1 and Mathlib 4.34.1 at `d13f23b723b8a846827a245b89c10fc7d3f11612`. Neither the import closure nor the manifests identify a dependency on `strassen` or `poly_complex`. This is a provenance observation, with no inference about the authors' mathematical influences.

The [source scanner](source_scan.py) is a lexical check. For instance, the two lowercase hits for `partial` in the solution are occurrences of a local name with a prime. A clean string search is insufficient to rule out axioms. The export audit below counts actual axiom declarations.

## Which checks were external?

At the 30 December 2026 15:40 UTC update of the [MIT record](https://math.mit.edu/~drew/gln/) **six of eight checks passed**. These were the challenge export, [comparator](https://math.mit.edu/~drew/gln/record/check-gln/Results-comparator-collect/log), [con-leche comparison](https://math.mit.edu/~drew/gln/record/check-gln/Results-con-leche-compare/log), con-leche, [nanoda](https://math.mit.edu/~drew/gln/record/check-gln/Results-nanoda/log) and [Lean paranoid](https://math.mit.edu/~drew/gln/record/check-gln/Results-lean-paranoid/log). Comparator succeeded with a wrapper setting `MIMALLOC_GENERIC_COLLECT=1000000` inside the kernel sandbox. MIT reports using the same comparator, configuration, exports and Lean kernel. The run with default allocator settings ended without a verdict. Neither con-ron run returned a verdict because of the size limit. Nanoda ran separately even though the submitted comparator config disables its integrated run. These outcomes are external evidence and are not counts of independent mathematical readings. The successful comparator run ended at 13:01 UTC on 30 December. MIT checked against the public challenge. Whether the definitions faithfully express a proposed mathematical interpretation still requires reading them.

## What was reproduced here?

I built the challenge in a separate directory with the pinned Lean and Mathlib, using the Mathlib cache. The [exporter](https://github.com/leanprover/lean4export/tree/076e8e57707e813375e8f9da8bf989799ace9680) was rebuilt at the specified revision. The challenge was exported with the exact ordered list of requests including 33 support names. The resulting 1,081,293,505 bytes match the [published digest](https://math.mit.edu/~drew/gln/exports/SHA256SUMS). The solution was obtained as the [published compressed export](https://math.mit.edu/~drew/gln/exports/Results-solution.ndjson.zst) and checked by digest in both forms. Its 99.7 GB were streamed. This does not claim a fresh full build of the solution on this host.

| Object | Bytes | SHA-256 |
|---|---:|---|
| Local challenge export | 1,081,293,505 | `8877c7ea795aab5af1b892d4075718b2ac6d5c36be3914a2c45814faa4363803` |
| Compressed solution | 12,186,304,173 | `257599ce1ff67123c6f83d8e811325f8a4a8e78fc0b979e37ea6f631adcb9594` |
| Solution export | 99,741,333,546 | `c3072ccce91fe4e6e9cd4019a5508ec39d721cca6058f24f0f20f2fb586dc5c7` |

### Counts and what they count

In [lean4export 3.1](https://github.com/leanprover/lean4export/blob/076e8e57707e813375e8f9da8bf989799ace9680/format_ndjson.md), one inductive declaration record can contain many named constants. Expression IDs are file-local and can be shared. A projection includes a reference to its structure type.

| Count | Challenge | Solution |
|---|---:|---:|
| Lines of NDJSON | 19,844,093 | 1,714,615,667 |
| Declaration records | 114,378 | 2,314,919 |
| Named constants | 119,657 | 2,375,809 |
| Expression nodes | 19,009,484 | 1,691,763,039 |
| Direct occurrences of `sorryAx` in types, counted by named constant | 0 | 0 |
| Directly admitted bodies | 516 | 0 |

The 3,858 requested names consist of 29 public names, 3,337 names of the form `…._proof_N`, and 492 other auxiliary names. The 516 direct admissions are the 29 plus 487 of the 492. The remaining five are instances. The 516 names agree **as a set** with the justifications in the successful external [comparison log](https://math.mit.edu/~drew/gln/record/check-gln/Results-con-leche-compare/log). For the solution the only axiom records are `propext`, `Quot.sound` and `Classical.choice`. Every primary result reaches all three. Quotient primitives have their own record kind.

A supplementary check of what the statements depend on follows references through types and definition bodies in the **challenge**, stopping before theorem bodies. It finds 25,674 constants for the 29 roots together, including the 29 roots and **116 additional admitted names**. This explains why a local theorem about a perfectly legitimate definition in the challenge can inherit `sorryAx`. One must distinguish a proof that explicitly assumes the result under study from an inherited hole in a supporting definition. [Alignment data](../../../artifacts/campaign57_pilot/gln_alignment.json) contain the counts per root.

### Syntactic agreement

The [comparison reader](compare.cpp) interns full keys, including constructor, children, level and parameter order, literals, de Bruijn indices, binder flags, let dependency and projection type and index. It ignores the display name of a bound variable. It does not beta-reduce, unfold, apply proof irrelevance or compare the full inductive metadata, safety flags and recursor rules. It is an independent structural diagnostic. Kernel evidence is separate.

* The challenge matched itself on all 119,657 names. [Perturbed controls](../../../artifacts/campaign57_pilot/gln_compare_controls.json) check the distinction between renaming a binder, changing its de Bruijn index, altering an argument and dropping a declaration.
* The solution had 119,648 challenge names. The nine absent names comprise `sorryAx` and eight generated auxiliaries, all outside the comparison requests. All 3,858 requests are present, including all 516 named holes.
* All 29 source headers agree after whitespace normalization. After elaboration, 3,824 requested type expressions agree directly. Of 34 remaining differences, 30 are on generated auxiliaries and four are on directly admitted statements. Three of the four are public. The fourth is `EtaleCohomologyTheory.cmp_symm_smul_toZModPow`. The three public names are `Results.hasse_weil_smooth_proper` and the two bundles using it, `Results.automorphyOfMotives` and `Results.riemannForMotives`. It would be premature to call this a change of theorem on syntax alone.

### What actually differed?

All four differing admission types have the same explanation. In one dependent function type a binder marked `default` on the challenge side is marked `implicit` on the solution side. In particular the three public differences all show the same binder in one conjunct. The [expression comparison](../../../artifacts/campaign57_pilot/gln_conversion.json) locates it with a path from each root. This is a distinction an elaborator can use to infer a missing argument. It does not change the quantified domain or conclusion here.

We still need to compare the definitions behind the statements. [The recursive check](interface.py) follows all types and all non-theorem bodies, stopping before proofs of theorems. It uses both actual term graphs. A second traversal closes every inductive family under its associated types, constructors and recursors and includes all four quotient primitives together. Edges in this table count distinct names per source and edge kind, before adding package membership.

| Traversal starting from 29 public names | Names on each side | Type edges | Body edges | Differing types | Differing definition bodies | Admissions including the 29 |
|---|---:|---:|---:|---:|---:|---:|
| Direct dependencies | 25,674 | 396,661 | 236,144 | 40 | 2 | 145 |
| Whole inductive families | 34,255 | 620,242 | 379,810 | 63 | 4 | 170 |

In each row the names, kinds, universe parameter lists and the two directed graphs agree exactly. Every type and non-theorem body agrees under the comparison above once the visibility flags on lambdas and dependent function types are erased. [The data](../../../artifacts/campaign57_pilot/gln_interface.json) list the differences. The [tests](../../../test_composition57_gln_interface.py) retain changes of de Bruijn index, binder kind and argument position. A synthetic mutual pair checks the second traversal.

There is **no claim of identical exports**. Across the entire intersection of names, ignoring the 516 admitted bodies, 102 of 108 type mismatches and 105 of 119 body mismatches disappear with this convention. The other six type changes include a universe parameter change and concern generated helpers in `GaussianFoundations.Sections.copy` and `GaussianFoundations.Sheaf.images`. None lies in the enlarged statement traversal. The remaining 14 body changes include those six helpers. Eight others involve proof terms. The two traversals intentionally ignore theorem bodies, including 44 and 64 different unadmitted theorem bodies respectively before erasing the flags. Checking that a proof is valid is a different question from asking whether its syntax matches.

### Independent checks and locally built examples

I used the [con-leche checker](https://github.com/leanprover/con-leche/blob/master/README.md#comparing-a-challenge-with-a-solution) from the official [Lean 4.37.0-rc2 release](https://github.com/leanprover/lean4/releases/tag/v4.37.0-rc2), with `--verified` and one worker. This is the checker version, separate from the 4.34.1 build. The local runs use separate working directories and processes, restricted to one CPU. They check exports of the selected statements and all the declarations they require. They share checker technology with one of MIT's checks. They do not constitute a second independent implementation of Lean.

* [Audit.lean](Audit.lean) lists 65 entry points from the source build and the new work, including [WaveAt](WaveAt.lean), [Translation](Translation.lean), [Cup](Cup.lean) and [Third](Third.lean). The combined 112,619 declaration records, 116,168 named constants, passed the checker. The SHA-256 of that export is `e8bd92e2b1022859cd859472909a549fec595210b7f36a24ea6f12b9415192e1`.
* As a separate reading, I extracted the dependencies of [the ordinary Riemann hypothesis theorem](wave.md) from both the locally built library and the public solution. The public selection passed the checker, with 109,505 records. All **112,923 names** agree on kind, level parameter lists and the compared expressions up to binder visibility. Before erasing that last annotation 112,172 agree. There are 22,927,371 expression nodes in each selection. The two files differ in ordering and retained names. This is a comparison of the actual proof as compiled, without a new proof of RH here.
* For [the original twist separation theorem](group_ring/README.md), 12,375 of 12,392 names agree under the original convention and all agree after erasing visibility. In a separate test the checker accepts our alternative proof on the **exact original type**, retaining the published version of every shared dependency.
* For [the K3 projector application](k3lattice.md), [ProjectorUse.lean](ProjectorUse.lean) is intentionally written against the specification. It inherits 94 admissions. The checker accepted the 75,777 records of that export against 75,414 records extracted from the solution and justified all 94. This check is stronger than accepting the placeholder module at face value. [FromResult.lean](FromResult.lean) takes the proposed result as an explicit hypothesis, so proving its implication does not itself establish that result.


## Additional applications and unfinished checks

The [checkpoint receipt](../../../artifacts/campaign57_pilot/gln_checkpoint.json) distinguishes source elaboration, independent checking and interruption. [Its reader](checkpoint.py) compares local Lean sources with the copies used, regenerates the three clients from pinned inputs, reads axiom lists and checker outputs, and compares the two delivered sets of changed declarations. It does not rebuild the solution. A receipt records what an earlier run reported. For fresh verification use [the replay instructions](reproduce.md).

| Application | Completed evidence | Remaining obligation |
|---|---|---|
| [Number-field tensor applications](client/README.md) | The checker accepted the two edited selections with 128,261 and 120,771 declaration records. In each, comparison of common names changes one body and no types. The first original and its replay passed separately with 128,079 records each. | Finish the second original and the [whole five-call test](client/contexts.md). The single-variable variant elaborated separately. |
| [Finite toric geometry](monomials.md) | The reported theorems in [Support](lattice/Support.lean), [Union](lattice/Union.lean) and [Hull](lattice/Hull.lean) use only the permitted standard axioms. The scripts use the pinned toric definitions. | The geometric hypotheses of `Panel.hull_union` must be supplied. The application to fixed evaluations and proof of density are mathematical arguments. |
| [Jacobian observations](jacobian.md) | [PolarCounts](lattice/PolarCounts.lean) and `on_basis` and `from_pairs` in [Roots](lattice/Roots.lean) report no additional axioms. | The remaining [conditional applications](lattice/Consequences.lean) carry `sorryAx` through definitions in the challenge. The equality with the required solution definitions has not been kernel-checked for this extension. |
| [Filtered application](crystal.md) | The stated comparisons elaborated, with admissions inherited in the challenge context. A combined file with the real solution prefix was assembled. | The independent checker had reached 50,000 declarations. No acceptance result for that combined file was obtained. |
| Public types | The [58 terms](../../../artifacts/campaign57_pilot/gln_conversion.json) were generated and read back for both directions on all 29 types. The corrupted forward term for 17 failed with a type mismatch at `LVIITypeCheck17Forward` as intended. | The positive checker comparison had reached 350,000 declarations when stopped. Structural agreement and successful rejection of a control cannot substitute for its verdict. |

The reboot interrupted seven independent checks and three export selections. The [checkpoint](../../../artifacts/campaign57_pilot/gln_checkpoint.json) records the last progress markers on the comparisons labelled `both`, `realperiod`, `g1`, `qb`, `tpu`, `tpualt` and `five`. Work on `qbalt`, `joint` and `intersection` stopped at selection, before a final checked export. These are our experiments on particular subsets and proposed proof changes. MIT's result concerns the published solution. No claim here extends that result to our edits or identifies a new proof of any public conjecture.
