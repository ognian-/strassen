# Reaching the number-field tensor product argument in Lean

[How to reproduce](reproduce.md) · [Question](../diagonal.md) · [Earlier substitution](../group_ring/README.md) · [Reproduction environment](../reproduce.md) · [Review](../../../campaign57_gln.md)

The [proof of `SolubleTowers.step1`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L357-L405) calls a separation theorem for **all ordered pairs**. Its final five lines retain just the pair of identity elements and the fact that its summands occur in the total. The [caller](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/Assembly/SolubleTransfers/ArtinAndTensorProducts.lean#L47-L54) explicitly supplies `algebraicTwistSeparation_holds`. This gives a precise test for the earlier question of what information a computation can safely forget.

## What changes mathematically

The key is to separate two uses of characters.

1. For a common decomposition we need to distinguish any two different labels somewhere outside any given finite set. One coordinate in which they differ suffices. Use the original [one-character construction](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L282-L302) at a fresh split place. Restriction to its units detects the chosen coordinate, while every other conjugate is trivial there. Use that character on the first or on the second axis, with the identity character on the unused axis.
2. To identify the selected summand at one prescribed good split place, use the same conjugate on both axes with order greater than twice the total list length and trivial values on the other conjugates. At powers $0,1,2$ the labels have three classes according to the number of selected coordinates. A [three-row calculation](../group_ring/Three.lean) isolates the class with both selected. Positive power sums determine the target list. The [formal theorem](../group_ring/Axis.lean) keeps a **single global decomposition** for this local argument.

The proof still assumes the global packet laws, a supply of split places and the character constructions. It does not construct an automorphic lift from a finite set of measured places. Each request for three local measurements can depend on the place. The stronger conclusion of the original separation theorem remains useful elsewhere.

## Three signatures

[prepare.py](prepare.py) insists on the source hash for revision `9924a35`. It uses the original setup, the first eight laws and the last membership step, with [AtPlace.lean.in](AtPlace.lean.in) supplying the new character choices. The generated `Direct.lean` is a new module. The original source tree and all published data are left intact.

| Theorem in `SolubleTowers` | What is supplied |
|---|---|
| `step1_diagonal` | `BaseChangeAndInduction.Glob`, `Mark`, `SplitC`, the induction and base-change conjuncts at admissible cyclic extensions, and the nonunitary transfer hypothesis |
| `step1_reduced` | Arguments of `step1` with `AlgebraicTwistSeparation` removed. The stronger original packages supply the smaller ones. |
| `step1_replacement` | Original argument list and conclusion, using `step1_reduced` and ignoring the separation argument |

A theorem of weaker input requirements and the successful use of that theorem in an existing proof are separate claims. The following checks are intended to distinguish them.

## Using the actual definitions

A conventional rebuild imports a large part of the project. For a selective test the public export supplies all the declarations needed for `step1`. Prune only after keeping whole inductive declarations, their recursors and the quotient package. The resulting 128,079 records contain 131,681 named constants. The independent kernel accepted this original selection.

[Probe.lean](Probe.lean) compares the selected names against an environment containing Mathlib and the local [Axis](../group_ring/Axis.lean) development. It finds 17,614 missing names. From the public selection [encode.py](encode.py) reads their 17,265 complete declarations, comprising 3,174 safe definitions, 13,917 theorems and 174 inductive packages. It preserves the terms in a compact format. There are 11,795,585 expression nodes, 153,446 name nodes and 18,898 nonzero-indexed levels. The 151,646,132-byte file has SHA-256 `07233320a8fc0ac2fe9ae32e1588f0c38ff5f45b4923c3a47066cc07b7edbb78`.

[Replay.lean](Replay.lean) reconstructs the terms, requests kernel checking for each declaration through `Environment.addDeclCore` with `doCheck := true`, and lets Lean regenerate the recursors. The format has no command for an axiom or unsafe definition. [Rebuilt.lean](Rebuilt.lean) also restores the elaborator's abbreviation annotations on specific aliases. The export contains kernel declarations but does not restore all the elaborator's attributes or open namespaces. Each new theorem prints its axiom dependencies.

I tested the replay by exporting the original `step1` again. All 131,681 names agree with the publication on declaration kind, level parameter lists and the [compared expressions](../verification.md) after ignoring binder visibility. Before that erasure 290 names have some difference, 224 in a type and 231 in a body, with overlap. This cross-check concerns actual expressions and the comparison convention, including its limitations for inductive metadata. The independent check of a replacement below uses *the publication itself* for every shared dependency.

## Is the first application typical?

I followed references through the [exported terms](../paths.md) and then scanned all 2,375,809 named constants for direct uses, distinguishing types and values. The [trace](../../../../artifacts/campaign57_pilot/gln_applications.json) records 14 targets. The part of the graph between the public roots and those targets has 2,125 vertices and 5,130 distinct value edges. [The program](applications.py) checks last-edge deletions by two methods and retains the distance from each primary root.

Both paired character lemmas for high order and joint ramification have exactly two direct users, [`SolubleTowers.step1`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L357-L405) and [`AdmissibleClasses.T.step1G_of`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/AdmissibleClasses/TensorProducts/SplitPlaces.lean#L83-L130). Both single-character lemmas for conjugates have one, [`SolubleTowers.Qb.core`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SystemsOfForms/ConjugateSystems.lean#L410-L473), which occurs only in [`SolubleTowers.N.sep1`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SystemsOfForms/ConjugateSystems.lean#L478-L526). All the direct occurrences are in values.

The general proof `SolubleTowers.algebraicTwistSeparation_holds` has **five** direct users in the export. Each user supplies it to one of these arguments.

| Argument receiving the proof | Where the result is used |
|---|---|
| `step1` | [Closed implications](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/Assembly/ClosedImplications/Part01.lean#L462) and [the soluble tower](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/Assembly/SolubleTransfers/ArtinAndTensorProducts.lean#L48) |
| `step1G_of` | [Admissible classes](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/AdmissibleClasses/TensorProducts/SplitPlaces.lean#L131) |
| `N.sep1` | [A cut in the admissible fields argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/Statements/AutomorphicForms/AdmissibleFields/NonNormalExtensions.lean#L168) and [one-variable separation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/Assembly/SolubleTransfers/Main.lean#L7) |

Each route carries all 18 of the affected primary results. Even removing **all three tensor-product calls** would leave the general theorem visible from all 18 by way of the two one-variable calls. The other members of the 24 primary declarations have no value-only path to the general result. This illustrates why editing just the most conspicuous use can leave a dependency completely intact. A search through the repository alone would also include [an all-fields argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/AllFields/TensorProducts.lean#L45) absent by name from the export. No claims about unreachable source variants follow.

## Two further substitution tests

The [admissible-class preparation](other.py) starts from the original split-place calculation, retaining its induction data and its specific choice of places. Both tensor proofs use exactly the same [local code](AtPlace.lean.in) with names adjusted for the two scopes. Its first task is a place away from a finite set where one pair of labels differs on units. Its second is one mark, used on each tensor axis at the current place. Only the identity pair needs to be recovered.

The [single-character construction](single.py) instead needs just one selected conjugate versus the sum of all the others. To distinguish two different conjugates somewhere, choose a fresh split prime whose residue cardinality is greater than two and prescribe a unit character of order the residue cardinality minus one on just one of the conjugate places. The other conjugates are trivial there. The proof uses a possibly different prime for each pair and each forbidden finite set. For the unramified comparison, the selected value is raised to a nonzero signed local degree $n$. Requesting a primitive root of order $|n|(N+1)$ gives order exactly $N+1$ after restriction. All unselected values are one. Here $N$ is the larger of the selected size and its complement. With the global decomposition fixed, [one comparison in addition to the base](../one_variable.md) now suffices. The construction still uses the original availability of global characters with the required prescriptions. This arithmetic and the [formal choice of one summand](../group_ring/SingleTarget.lean) play different roles.

The [character argument for many labels](../separation.md) remains useful for a stronger output. For example, the [power readings and menus](../menus.md) measure distinct information costs in local and global character models. The small number of observations in these tests is for the restricted task at a prescribed place. It counts neither the global existence assumptions nor the cost of constructing a character.

## What changed in checked proof terms

The [checkpoint record](../../../../artifacts/campaign57_pilot/gln_checkpoint.json) compares the original and changed selections by name. Both alternative proofs passed `con-leche --jobs=1 --verified` with the published shared declarations. The direct application also has a separately checked original and reimport. The second original did not reach a separate verdict before the reboot.

| Body replaced | Original names | Shared names | Dropped | Added | Checked records in replacement |
|---|---:|---:|---:|---:|---:|
| `SolubleTowers.step1` | 131,681 | 131,671 | 10 | 194 | 128,261 |
| `AdmissibleClasses.T.step1G_of` | 123,951 | 123,940 | 11 | 202 | 120,771 |

On shared names the [structural comparison](../verification.md#syntactic-agreement) finds exactly one changed proof body per selection. No type changed. Both selected closures drop the two helpers for paired high order and paired ramification. The alternatives add more declarations than they drop. The result is a reduction in the input required by a local extraction step. It does not show a reduction in proof length, runtime or global hypotheses of the public statements.

The one-variable `SolubleTowers.N.sep1_replacement` also elaborated locally and its reported dependencies use only the ordinary three axioms. The comparison using the published dependencies stopped while selecting declarations. The same interruption affects the [joint five-application experiment](contexts.md). The [reproduction guide](reproduce.md) separates how to perform these tests from which ones have a verdict.
