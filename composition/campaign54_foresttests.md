# Campaign LIV · Which axes meet, and where is the centre?

[One-edge control and source hypotheses](campaign54_sectiontests.md#forests-with-measured-increases) · [Calibration failures](campaign54_forestrepair.md) · [Adaptive strategies](../artifacts/campaign54/foresttree.json) · [All shortest fixed panels](../artifacts/campaign54/forestcover.json) · [Reading values instead of bits](../artifacts/campaign54/forestreads.json)

With six labelled axes and at most two edges, **the only shortest fixed binary design correcting one wrong answer asks every four-axis question once**. Those same fifteen readings, kept at full precision, determine the entire matrix even with one arbitrary error. The truthful optimum uses only triples. It is also unique up to relabelling. The two designs have no question in common.

## Two observation contracts

Work in the [formal positive definite forest class](campaign54_sectiontests.md). A base $L=\lambda\det M$ and the six single increases are initially reliable. Write $C=M^{-1}$ and $A=I+C$. Its diagonal $d_i=L_i/L$ is known. A question on a subset $S$ increases each of its widths by one. Its value, in base units, is
$$
 V_S=L_S/L=\det A_{S,S}.
$$
The binary instrument returns just $[V_S<\prod_{i\in S}d_i]$. The value instrument returns $V_S$. All operations in the experiment are exact. A known normalization means $\lambda$ is given. Otherwise recovery includes $\lambda=L\det C$. Interpreting the values as section lengths still requires a realized family and the vanishings for the corresponding twists.

Signing $M$ by a bipartition turns the edge entries negative. The inverse then has positive entries precisely within each connected component, by expanding the inverse in powers of a nonnegative matrix as in the one-edge control. In what follows write $C$ in this sign convention. All principal minors are unchanged. Equality in the determinant bound for a positive definite matrix occurs exactly for a diagonal matrix. Thus a yes bit means that some component meets $S$ at least twice. Even **all** the bits see just the partition into components. Pair bits recover this partition.

There are 121 possible edge sets. The binary instrument has 81 responses when every subset is read. They consist of one empty pattern, fifteen single edges, forty-five disjoint pairs, and twenty connected triples. Each triple has three possible centres. In fact for a fixed choice of positive $C_{ii}$ put
$$
 r_{ij}=C_{ij}/\sqrt{C_{ii}C_{jj}},\qquad
 D=\frac{\lambda}{L\prod_i C_{ii}}.
$$
Choose any two edge correlations $p,q\in(0,1)$. The path with those correlations has endpoint correlation $pq$ by the zero in its inverse. Conversely this prescription gives a positive definite block of normalized determinant $(1-p^2)(1-q^2)$ with the indicated inverse zeros and signs, by taking the Schur complement of the centre. Disjoint edges have the same normalized determinant. For one edge it is $1-p^2$. Fixing $0<D<1$ therefore leaves **every nonempty partition and every centre** possible. The value $D=1$ detects the empty forest.

## Sharp binary costs

Repetitions are permitted. A fault changes at most one answer in the indicated stage. The following prices are for recovering the component partition.

| Promise | Faults | Adaptive | Fixed | Fixed panels with labels | Up to permutations |
| --- | ---: | ---: | ---: | ---: | ---: |
| At most two edges | 0 | 7 | 9 | 120 | 1 |
| Exactly two edges | 0 | 7 | 8 | 5,520 | 10 |
| At most two edges | 1 | 11 | 15 | 1 | 1 |
| Exactly two edges | 1 | 10 | 13 | 255 | 3 |

The at-most prices hold also with the empty case excluded. The [pilot's single-edge prices](campaign54_sectiontests.md#six-axes-and-one-false-reply) of eight and nine with one fault do not carry over.

**Adaptive lower bounds.** Both promises have more than 64 states. With one fault each of $n$ states needs $t+1$ disjoint transcripts at depth $t$, padding any early stop. Thus nine questions cannot handle even 65 states. For 80 or 81 states, ten questions would require that after the first split into $u,n-u$, both $10u+(n-u)$ and $10(n-u)+u$ be at most 512. The possible yes counts for sizes two through six are $11,31,55,75,80$. None works. The [constructor](fiftyfour/foresttree.py) keeps the two disjoint sets with zero and one previous errors, uses the same weight bound at each node, and records the first winning question. The [tables](../artifacts/campaign54/foresttree.json) contain 80 and 64 active nodes without a fault and 665 and 535 with one. The independent replay reconstructs mismatches from actual answers at every step. It covers the truthful transcript and every possible fault time.

**Fixed lower bounds and classification.** Let $d$ here denote the required word distance, one or three. For every unordered pair of possible partitions list the subsets of axes where their bits differ. A panel must cover each list at least $d$ times. This is sufficient by disjoint Hamming balls. A minimal panel never uses more than $d$ copies of any question. The [constraint generator](fiftyfour/forestcover.py) takes the smaller nonempty promise even for the at-most lower bounds. The upper checks put back the empty state.

The [integer enumeration](fiftyfour/forestcover.cpp) splits the 57 useful or potentially useful questions into twenty triples and the rest. The following details specify a reproducible exclusion of every shorter panel.

1. Group lists by their numbers of supporters at each subset size. In any family, sum the unsatisfied demands. Divide by the maximum contribution of one available question, rounding up. The same sum before starting bounds how few triples can be selected given a total budget, using the separate maxima on triples and other questions.
2. Enumerate sorted multisets of triples through the proposed budget. Keep a prefix only if it is lexicographically least under all 720 label permutations. A permutation improving a prefix also improves any sorted extension upon sorting the whole permuted list. Count triple contributions exactly with three bit positions per question.
3. At each eligible prefix, freeze all triple multiplicities and pay the remaining demands with other questions. A demand equal to the remaining budget restricts every later question to that row. Greedily accumulate demands with disjoint supporter sets for an additional lower bound. If a completion is still possible, pick an unpaid row. Branch on its first selected supporter in a fixed order. The chosen supporter stays available. Earlier ones are excluded in that branch.
4. Any completion with budget left would refute minimality and terminates the check as a failure. Expand complete panels under the 720 permutations, retain one per orbit and compare every pair of answer words. The [archive](../artifacts/campaign54/forestcover.json) includes prefix counts, recursive calls, the representatives, distances and labelled orbit sizes. The fifteen-question check reaches 1,257,788 canonical triple multisets at depth fifteen. There are no earlier completions. No numerical optimization tolerance enters the proof.

## The cost of the missing magnitudes

Suppose now that only the partition has been retained. Pay for **pair values** on top of it. One such reading recovers $C_{ij}=\sqrt{d_i d_j-V_{ij}}$ in the nonnegative sign convention. The fault budget in this table is independent of the earlier binary test. Costs refer to full matrix recovery.

| Partition | Normalization | Honest | One error, adaptive | One error, fixed |
| --- | --- | ---: | ---: | ---: |
| Empty | Either | 0 | 0 | 0 |
| Single edge | Unknown / known | 1 / 0 | 3 / 0 | 3 / 0 |
| Two disjoint edges | Unknown / known | 2 / 1 | 5 / 3 | 6 / 3 |
| Three connected vertices | Unknown / known | 3 / 2 | 7 / 5 | 9 / 5 |

With unknown normalization on a path, **all three** readings are necessary even if only the centre is requested. For the larger and smaller readings $u>v$ on two incident pairs the third could be $uv$ or $v/u$ in correlation units. They give different centres. The minimum of the three correlations identifies the endpoints. With known normalization two readings determine the last by the [one-missing-pair argument](campaign54_sectiontests.md#the-value-of-knowing-the-normalization). One reading can fail since the other two can trade places.

For a lower bound with one fault, take unequal edge correlations. Every one of the three entries can be changed individually while the others are held fixed, as the preceding two-completion argument shows. The same single-coordinate changes are available on independent edges with unknown normalization. With $m$ such necessary entries, a fixed design needs $3m$ questions. On a truthful adaptive path each must be read twice. At the last compulsory second read an adversary can give the alternate answer. A further question is needed to distinguish which reading lied. Reading twice and breaking the first disagreement by a third question achieves $2m+1$.

For a connected triple with known normalization, read one pair once and the other two twice each. Different candidates disagree on at least two distinct pairs, so their five answers differ in at least three places. For necessity take equal edge correlations. Just three possible placements of the smaller entry remain. Any nonconstant pair test isolates one placement. With four questions, the larger branch after this split would need $2\cdot4+1=9$ transcripts in the eight available places. All these arguments allow a faulty value that is itself a legitimate measurement.

## Retain the values at the original questions

For the unpromised problem there is a second way to pay. Keep the actual magnitudes that produced the optimum fixed binary answers. **No additional reading is needed**, with the same fault allowance. This concerns what the binary-optimal designs already measure. The lower bounds above charge pairs after the other values have been discarded.

* With a possible lie, the unique design is the fifteen four-sets. Correct the binary partition first. For a path each of its three pairs occurs alone in the restricted triple exactly three times, by excluding its third vertex and one of three outsiders. Divide out known singleton factors and take a majority. A single edge occurs six times. In a matching each edge occurs five times without its partner. One bad reading can leave the binary bit correct and the magnitude wrong, so the majority is still needed.
* With truthful readings, number the axes 1 through 6. The nine triples are $123,124,135,245,345,236,146,346,156$. Adding the omitted triple $256$ would cover every pair twice. This is a $2$-$(6,3,2)$ design. For a matching, a triple cannot contain both edges. For a connected triple, at most one pair can be seen only in the full triple, since the only pairs occurring once are those of $256$, itself absent. If such a pair $ij$ occurs, the other two magnitudes and the triple determinant determine it. Indeed for third vertex $k$ put $z=C_{ij}, b=C_{ik}, c=C_{jk}$. The determinant varies with $z$ as $-d_k z^2+2bcz$ plus a constant. For an admissible path $bc\le C_{kk}z<d_kz$, by the product rule for correlations. Choose the root above $bc/d_k$.

The [value decoder](fiftyfour/forestreads.py) checks all 121 edge sets at three parameter settings, using actual determinant expansions. Its 11,253 trials on the larger panel include two substitute readings at each position as well as a clean run. The smaller panel has 363 clean trials. This supplies a return test for [harmonic readout](campaign54_harmonics.md) and [geometric compression](campaign54_compression.md). A minimally sized binary instrument can leave enough information *before* rounding for a second decision. [Faulty calibration](campaign54_forestrepair.md) tests exactly when that reuse stops working.
