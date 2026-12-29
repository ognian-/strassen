# Arbitrarily long addition diagrams through eight cycles

[Prediction and reduction](fiftyseven/anonymity.md) · [General theorem](campaign57_gap.md) · [Enumeration](fiftyseven/skeleton.py) · [Signed transform](fiftyseven/_colours.cpp) · [Straight chains](fiftyseven/chains.py) · [All witnesses](../artifacts/campaign57/skeleton.json) · [All chain minima](../artifacts/campaign57/chains.json) · [Independent expansion](../test_composition57_skeleton.py)

In the anonymous Boolean model, **through eight cycles, the first price of every prime atom from five up agrees with a shortest straight signed chain to its order**. This is a finite comparison, with no bound on the number of gates at those budgets. The exceptional small axes have separate zero-cycle and triangle tests. Ordinary positive addition can be strictly more expensive. For example 31 needs seven ordinary additions. Five doublings and a subtraction suffice in six. There is also a gap for 89 that the general theorem alone does not force.

## What the entries mean

Use a supplied first-return layer for each variable. Against any larger prime, prescribe the preterminal variables of a successful straight program on the candidate atom and the last result on the origin. A sign reversal uses a zero leaf. Make any repeated input a separate equal variable and pay for the equality gate. An addition to a previously built component adds one independent cycle, counting all three incidences. In the chains below all newly constructed absolute multiples are positive and distinct, and the final multiple is the desired prime. This makes the test feasible there and infeasible at every larger prime.

| Minimum cycles | Atoms first exposed | Atoms costing more by positive addition |
|---:|---|---|
| 3 | 5 | none |
| 4 | 7 | none |
| 5 | 11, 13, 17 | none |
| 6 | 19, 23, 31 | 31 |
| 7 | 29, 37, 41, 43, 47 | 47 |
| 8 | 53, 59, 61, 67, 71, 73, 79, 83, 97, 127 | 71, 79, 127 |
| Above 8 | 89, 101, 103, 107, 109, 113 and every prime above 127 | outside the chain scan |

The 89 entry is **exactly nine**, since $1,2,4,8,9,10,20,40,80,89$ works. Each lower exclusion through seven except the extra gaps already follows from the [pilot envelope](lvii_pilot/loops.md) and [new theorem](campaign57_gap.md). For eight the complete minor census rules out 89. No multiple of it occurs. As the prime grows the old bound suffices again. These exclusions compare the atom with any larger prime whose own rank drop is also absent at that budget. There is one important qualification when comparing **just a specified pair**. A cheaper program may accept the larger prime and reject the smaller, for instance 31 against 29. The entry for 29 is its price against a generic larger axis and also its price against 37. More precisely, for two primes at least five within the covered range, their pair price is the smaller of the two first prices when that price is at most eight. If both entries exceed eight the pair price exceeds eight.

To see this qualification, if $q>p$ has an earlier exposing chain, test its output at $q$. At $p$ it cannot vanish, and an earlier multiple leaving the requested atom there would also reject. Conversely if no nonzero minor is divisible by either prime then the [simultaneous nonzero and lift arguments](lvii_pilot/loops.md#proof-part-2-simultaneous-nonzero-requirements) apply. For the new exclusions the primes are above $3b-1$ and the strict counting bound suffices. For smaller cases use the proved small budgets in the pilot. The same argument applies when transporting the other prescribed layers on equal-height axes.

## From arbitrary lengths to a finite certificate

1. Delete edges outside perfect matchings of a nonzero minor. Split its remaining support into components. Each nontrivial piece is bridgeless, since comparing matchings puts each varying edge on an alternating cycle. A forced pair has absolute determinant one. A component of degree two throughout is a cycle with determinant zero or absolute value two.
2. With the [vertex split](fiftyseven/anonymity.md) lower all higher degrees to three, retaining degree-two vertices. The split preserves absolute determinant by a unit elimination. Suppress two consecutive internal degree-two vertices at a time by their unit pivot. This may change a sign and create parallel edges, which remain separate. The result is a balanced expansion of a cubic multigraph on $2b-2$ branching vertices. Selecting which $b-1$ are on the row side determines whether each edge is direct or has one subdivision. Fix vertex zero on the row side by transposition.
3. Enumerate these connected skeletons by order of discovery. At each vertex choose a multiset of remaining known vertices and a partition of the remaining degree among new ones, naming new neighbours in decreasing multiplicity. Every connected graph admits this naming. Check connectivity with each edge deleted. Through six cycles retain repeated presentations. At seven and eight, also discard any presentation admitting a strictly smaller sorted adjacency list. The code tries every first vertex and new-neighbour permutation, comparing successive rows. A lexicographic minimum uses discovery order with higher multiplicities first. Thus this pruning cannot discard the last representative.
4. Vertex sign changes normalize a spanning tree. On a subdivided edge normalize one half as well. There are exactly $b$ independent chord signs to vary. Sum signed matching terms into bins by their selected chord bits at all-positive base signs. A partial selection specifies at most one matching because differences of perfect matchings are cycle vectors and chord restriction is injective on cycles. Each signing is a binary character of the selected bits. A Walsh transform therefore gives every signed determinant up to common sign. The data include one colouring and sign choice for every absolute value. Rebuilding the integer matrix and expanding by its rows independently verifies these values.
5. For each prime first appearing as an absolute determinant $p$, the [archive](../artifacts/campaign57/skeleton.json) includes a nonzero kernel vector modulo $p$ from the adjugate. A column survives since otherwise every cofactor would be divisible by $p$ and a determinant of valuation one would be impossible. Its support gives an actual layer prescription, with zeros elsewhere. Matrices with up to three signed entries per row can be used as individual addition gates, inserting signs, equal copies and fresh zero leaves as needed. This is a second realization independent of the chain.

| Cycles | Retained presentations | Balanced colourings | Signed evaluations |
|---:|---:|---:|---:|
| 2 | 1 | 1 | 4 |
| 3 | 2 | 6 | 48 |
| 4 | 18 | 180 | 2,880 |
| 5 | 195 | 6,825 | 218,400 |
| 6 | 2,579 | 324,954 | 20,797,056 |
| 7 | 365 | 168,630 | 21,584,640 |
| 8 | 2,602 | 4,465,032 | 1,143,048,192 |

At six cycles a single expansion gives $0,\ldots,26$ and $31,32,33$. At seven it gives $0,\ldots,50$ except 45, then $63,64,65$. At eight it gives $0,\ldots,84$ except 75, then $94,\ldots,98$ and $127,128,129$. The full spectrum of nonzero absolute minors also includes smaller budgets and products at total cost at most the budget. This distinction matters. The values $27=3^3$, $45=5\cdot9$ and $75=3\cdot5^2$ occur at budgets six, seven and eight respectively by products. A collection can be connected with tree extensions while retaining the original minor. The prime exclusions survive these products.

## Independent comparison to straight programs

The straight scan starts with absolute value one. At each length keep every distinct set of currently available positive magnitudes. Extend by an unused sum or, for the signed scan, a nonzero absolute difference. Repeated magnitudes are unnecessary with reusable inputs. For positive addition one may sort by value since operands are smaller. In the signed search smaller new values are allowed. The number of available sets before the eighth step is 7,499 or 10,410 respectively. The scan records first attainment both of the prime and of any positive multiple, which agree on this range. Agreement with the general diagram prices through eight suggests a further test at nine. No reduction of general simultaneous systems to straight chains is assumed.
