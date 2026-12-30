# Nine cycles of anonymous addition

[Prediction](fiftyeight/orients.md) · [Gate model](lvii_pilot/loops.md) · [Earlier reduction](campaign57_skeleton.md) · [Orientation count](fiftyeight/_orients.cpp) · [Native outputs](fiftyeight/receipts/cycles9.txt) · [Replay](fiftyeight/orients.py) · [Exact data](../artifacts/campaign58/orients.json) · [Independent expansions](../test_composition58_orients.py)

**The agreement with straight signed chains extends through nine cycles.** At this budget fifteen new prime axes can be distinguished from any larger supplied one. The long gap below 191 is real. It includes 179, outside the range settled by the [general gap bound](campaign57_gap.md).

| First exposed at nine | Positive addition also suffices at nine | Signed chain needed to attain nine among straight programs |
|---|---|---|
| 89 through 113 | 89, 101, 103, 107, 109, 113 | — |
| 131 through 163 | 131, 137, 149, 163 | 139, 157 |
| Above 163 | 193, 257 | 191 |

The table includes only new axes. For example 97 and 127 already entered at eight. All prices are for existential incidence diagrams with supplied first-return layers, including fixed equalities, signs, zero requirements and arbitrary tree attachments. They count independent cycles of a component. An addressed visit and a population count are different observations.

## An orientation formula before any determinant

Use [the cubic reduction](campaign57_skeleton.md) of a nonzero minor. Ignore edges in no matching, take a balanced connected factor and split branching vertices to degree three. Unit elimination suppresses pairs of degree-two vertices. At cycle rank $b$ the resulting connected bridgeless cubic core has $2b-2$ branching vertices. Parallel edges retain their identities. Colour half the vertices row and the others column. Insert one subdivision on a same-colour edge. Allow either sign, keeping independent chord signs after normalizing a spanning tree.

**Lemma.** The number of perfect matchings of a balanced expansion equals the number of orientations of the original cubic graph having outdegree one at row vertices and two at column vertices.

On a direct edge, point it out of its row exactly when matched. On a subdivided edge exactly one endpoint is matched along it. At a row a matched incidence points out, at a column it points in. This gives a consistent orientation and the converse reads the matching at each endpoint. In particular no expansion of a matrix is necessary just to bound its determinant.

An orientation of the $b$ chords leaves one solution for the directions on the spanning tree when only the **parities** of the required outdegrees are imposed. Eliminate leaves towards a root. The root parity follows by summing degrees since there are $3b-3$ edges and $b-1$ rows. At a vertex of degree three the only forbidden value under this parity condition is outdegree three at a row or zero at a column. Two incident outgoing flags suffice to test that. Each is affine in the chord bits and row indicators. Precompute four allowed masks per vertex and intersect one mask from each vertex for any particular colouring. A count of set bits gives the permanent.

**Why the screening is safe.** The absolute determinant is bounded by the matching count and has its parity. All unresolved primes start at 89. A colouring with an odd count below 89 or even count below 178 contributes no new prime. Keep every other colouring and use the earlier exact signed Walsh transform. An omitted small connected factor cannot supply a missing prime when factors are multiplied.

| Cycles | Complete core presentations visited | Canonical cores | Balanced colourings | Sent to signed transform |
|---:|---:|---:|---:|---:|
| 7 | 51,967 | 365 | 168,630 | 168,630 |
| 8 | 904,039 | 2,602 | 4,465,032 | 433 |
| 9 | 17,890,282 | 23,811 | 153,223,785 | 2,029 |

The native generator processes vertices in discovery order, adding later neighbours nondecreasingly and naming a new vertex by the next free number. Every connected graph admits this presentation. Apply the previous lexicographic test on the sorted adjacency list and discard bridges. Complementing colours transposes the matrix, so fix vertex zero to a row. At seven the complete distribution of absolute determinants matches LVII. At eight the test uses 53 and 106 as cutoffs, recovers the complete earlier distribution of odd matching counts and all odd determinant counts at least 53. Every retained expansion is also counted directly during the signed calculation and must match its orientation count.

## Back to actual layers

Independently grow ordinary and signed sums from one, keeping reusable absolute magnitudes, up to nine operations. A duplicate value need not be paid twice. A pool can be pruned if even doubling its maximum at every remaining step misses 89. Small intermediate differences remain permissible when the old maximum already clears the growth cutoff. Test multiples, including even ones, as well as equality to the prime.

For every new prime the signed program reaches the prime itself. For example
\[
  1,2,3,6,12,24,48,96,95,191
  \quad\text{and}\quad
  1,2,3,6,12,24,48,96,97,193
\]
share the first seven additions. A repeated input can be duplicated using a zero leaf and an equality. Signs use a zero leaf as well. Each paid recombination adds one cycle. Require the previous variables on the specified first-return layer and the last on the origin. Every earlier coefficient is nonzero there, and the final one cannot vanish on a larger prime. The archive separately verifies a matrix of determinant magnitude $p$ and a nonzero vector in its kernel modulo $p$ for each new entry.

Conversely, an unresolved absence means **no** allowed connected minor at these budgets has a nonzero determinant divisible by that prime. Above 257 the odd bound and the bound on even multiples suffice. To pass to feasibility use the [simultaneous nonzero and lifting argument](campaign57_gap.md#from-ranks-to-prescriptions). Here $p-1>3b-2$ for every new candidate, including 89. The argument needs ranks on every column subset, which is why the calculation handles all minors. Thus two equal-height axes still absent can be exchanged without changing any such feasibility answer.

In particular the orders 179 and 181 remain interchangeable at nine. They separate at **ten**. Double after reaching 45 by $1,2,3,5,10,15,30,45$, reaching 90 and 180, then take the difference with one to test 179. The same computation with a final sum tests 181. A live unit walk would instead observe the first return directly. A shared point surviving through an addition circuit is the extra operation that the anonymous single-gate table lacks. Two live walks and the earlier [70-clock ambiguity](campaign57_calendar.md) remain useful controls.

This is a finite equality through nine. The orientation lemma bounds the full diagram model, but it does not turn an arbitrary simultaneous system into an equally short chain. Test the first unresolved mismatch at ten. Keep the existing incidence, omission, path and pre-aggregation instruments distinct from this Boolean result.
