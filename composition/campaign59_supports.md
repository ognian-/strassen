# Two pentagons in six proof selections

[Predictions](fiftynine/exportchecks.md) · [Earlier client experiments](lvii_pilot/gln/client/reproduce.md) · [Local comparison](campaign59_local.md#8-proof-status-and-return-tests) · [Name counts and witnesses](../artifacts/campaign59_verification/gln/supports.json) · [Reconstruction](fiftynine/_supports.py) · [All-distance checks](../test_composition59_supports.py)

## What the typed endpoint hid

The [earlier analysis](../artifacts/campaign57_pilot/gln_checkpoint.json) saw a shared proof body change at each of two clients. The third pair here compares `tpu` with `tpualt`. Both have terminal declaration `SolubleTowers.M.tpu`. We read the two roughly 9 GiB exports using the [expression comparator](lvii_pilot/gln/compare.cpp) and compared declarations by name. This is a syntactic observation. It measures dependencies and expressions independently of the [kernel checks](campaign59_local.md#8-proof-status-and-return-tests).

| Client | Shared names | Left only | Right only | Shared declarations with a changed value |
|---|---:|---:|---:|---|
| `s1` | 131,671 | 10 | 194 | `SolubleTowers.step1` |
| `g1` | 123,940 | 11 | 202 | `AdmissibleClasses.T.step1G_of` |
| `tpu` | 379,855 | 99 | 114 | `SolubleTowers.M.assembled_auxiliary_statement` |

The third comparison ends at the same named value with all shared types agreeing. The client refers to the changed theorem **both directly and through** `SolubleTowers.M.tpt`. The two unchanged bodies keep both paths. At the changed body the direct uses of `SolubleTowers.step1` and `SolubleTowers.algebraicTwistSeparation_holds` disappear and `SolubleTowers.step1_reduced` appears. The two older comparisons at the first two clients have their own population sizes. The unobserved multi-client rewrite is a separate question.

## A paid observation

A receiver sees an unknown one of six dependency sets in the order
\[
  0,1,2,3,4,5 =
  (\mathrm{s1},\mathrm{s1alt},\mathrm{g1},\mathrm{g1alt},
    \mathrm{tpu},\mathrm{tpualt}).
\]
Pay one per distinct name chosen in advance. The reply is membership in the dependency set. Requests concern either the client, the choice of proof, or the whole identity. Distance $d$ between every two incompatible answers is necessary and sufficient for up to $l$ lies and $s$ known erasures when $d=2l+s+1$. If a shorter distance occurs, erase up to $s$ disagreements and divide the rest between the two histories. The resulting reply is compatible with either. Otherwise the two reply sets are disjoint.

Write the mask of a name as $\sum 2^i$ over the sets containing it. We reconstructed the masks from six complete name tables. There are only fourteen nonconstant masks, including the four special names in their counts.

| Mask | 4 | 8 | 12 | 16 | 19 | 21 | 31 | 34 | 42 | 48 | 51 | 58 | 59 | 60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Names | 1 | 2 | 24 | 87 | 1 | 10 | 1 | 2 | 112 | 243,789 | 12,063 | 80 | 8 | 4,317 |

A further 119,598 names occur in every file. An **old** query must occur in at least one original set, so its mask meets 21. An **internal old** query must also avoid the three clients and three changed values. Overlap leaves four exclusions, one each at masks 12 and 19 and two at 48. We charge the identity of an actual name only once, with no repeated measurements of it.

| Question | Clean | One known erasure | One wrong reply |
|---|---:|---:|---:|
| Which client? | 2 | 3 | 5 |
| Original or changed? | 1 | 2 | 3 |
| Both | 3 | 5 | 8 |

These prices hold on all three menus. For the client alone, restricting to one representative of each pair gives a triangle. One cut hits at most two sides. Singleton cuts on the three clients attain $\lceil3d/2\rceil$ at these distances. For the edit alone use $d$ names with mask 21. For example, each of the two historical ratio helpers identified in the [third comparison](../artifacts/campaign59_verification/gln/supports.json) is such a name. The third row is sharp even though a clean joint answer needs only three bits. Four and six noisy questions, respectively, fail.

## The exact joint law, including exhausted names

In the next table $L$ counts how many available names separate 4 and 5 while also splitting the pentagon below. Distinct names are required even when their masks agree.

| Allowed menu | $L$ | Greatest feasible distance |
|---|---:|---:|
| All | 126 | 204 |
| Old | 12 | 90 |
| Internal old | 11 | 90 |

For every distance from one to the indicated maximum the least number of questions identifying the file is
\[
                 \boxed{\left\lceil5d/2\right\rceil+(d-L)_+.}
\]

**Lower bound.** Put $0,1,5,3,2$ around a circle. For every mask in the table the occupied vertices form a single cyclic interval, possibly empty or full. Each measurement contributes at most two separations along the five edges. To achieve distance $d$ this requires at least $\lceil5d/2\rceil$ measurements with nonconstant restriction. To separate 4 from 5 after exhausting the $L$ common choices one must buy at least $d-L$ additional measurements constant on the pentagon. Finally the numbers of names distinguishing 0 and 1 are 204, 90 and 90. The [cycle test](../test_composition59_supports.py) checks every order. On the full menu there are precisely two such five-cycles up to reversal and starting point, the other being $0,2,3,5,4$. No cyclic order of all six works, even for the internal old menu.

**Attainment.** Set $E=\min(d,122)$ on the first menu and $\min(d,10)$ on the others. Let $h=\min(d-E,2)$, reducing the bound two to one on the last menu. Let $i=(h-1)_+$, and take $j=\min(d-E-h,2)$ on the first menu and zero otherwise. Use the following multiplicities.

| Mask | Number | Mask | Number |
|---:|---:|---:|---:|
| 60 | $\lceil d/2\rceil-i$ | 51 | $\lfloor d/2\rfloor-j$ |
| 48 | $\lceil d/2\rceil-(h-i)$ | 58 | $d-E-j$ |
| 21 | $\min(E,10)$ | 42 | $(E-10)_+$ |
| 16 | $d-E-h-j$ | 31 | $h-i$ |
| 19 | $i$ | 34 | $j$ |
| 59 | $j$ | | |

An initial allocation of all $h$ savings to 48 failed at distance 124 on the full menu. It underpaid the comparison of 3 with 5. The displayed correction moves the saving for 19 to 60. The [finite verifier](../test_composition59_supports.py) checks nonnegativity, availability, total cost and all fifteen distances at all 384 menu and distance pairs. These bounded integer inequalities exhaust the stated ranges. A separate [search](fiftynine/_supports.py) confirms the small answers. Its state has one set of obligations per unit of outstanding distance. A hit moves a pair one level down. Repeated copies of a cut beyond $d$ cannot help.

## Return to context geometry

A single change to the proof of a shared intermediate theorem can preserve the end expression while changing many accessible names. The amount revealed by a name depends on its position relative to the full family of possible contexts. The first loss test comes from **where the available intervals end**. Conversely, testing all six files together exposes a failure of any one cyclic order which the five-file test can miss.

For a new client, first predict a cyclic subset and a pair outside its edge demands. Then insert all names and test whether a new cut crosses four edges. If so, try the new cut on the older family and measure which previously compulsory costs fall. Keep typed expressions, proof verification, file membership and actual execution costs separate. The diagram does not imply a rotation action on proofs or explain the external correspondence.

The [verification guide](fiftynine/protocol.md) explains how to rebuild this comparison. The small archive gives counts and examples, sufficient for all the finite price checks. Reconstructing the full census and the statement about bodies requires the large preserved inputs.
