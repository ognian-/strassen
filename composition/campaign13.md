# Campaign XIII · Restoring labels and pricing partial work

19 December 2026 · [Campaign XII](campaign12.md) · [Scope and pilot](campaign13_labels.md) · [Proofs for digits, direction labels, Fox H and set unions](campaign13_math.md) · [Driver](campaign13.py) · [Archive](../artifacts/campaign13) · [Tests](../test_composition13.py)

**The integer $3\times3$ program now uses 23 products and 66 additions.** One extra binary answer suffices to select a cheapest pruned program on the new library if the receiver has the reference intersection totals through triples. Without those totals a direct nine-bit lookup is much cheaper to execute. The direction example gives an independent arithmetic separation. A map that costs one state after fusion needs exactly two when the level site stays separate.

| Line | Finding |
|---|---|
| A · Compiler | Eleven programs at 66, with 38 ties on the follow-up search. One of the eleven minimizes all 511 resynthesized prices within that group |
| B · Lifting | Among 6,837 connected overlap graphs, 46 pass the local test and admit no flat rank-one section |
| C · Matrix rank | 10,238,458 of 10,623,470 fourteen-slot windows excluded over the binary field, including XII |
| D · Walsh | 56 remains sharp with one extra raw interface form shared between the two suffixes |
| E · Execution | Four probes per batch catch late drift, with a price on stationary streams |
| [F · Digits](campaign13_math.md#f-localizing-the-modulus-sixteen-test) | Nine- and ten-row certificates at modulus sixteen. No higher exponent in 672 third-deletion paths |
| [G · RDIC and direction labels](campaign13_math.md) | 2,540 of 3,078 failures certified. A fused versus separate wire gap persists under joint maps on a product family |
| [H · Fox H](campaign13_math.md#h-two-half-orders-recover-every-product-weight) | The two half orders determine product weights for all nonnegative profiles on four modes |
| [I · Inclusion–exclusion](campaign13_math.md#i-when-the-diagonal-cancels-by-itself) | An antichain of four charts has diagonal error $t^2-t^3$ with no unit toggle |

## A. Compiler and coverage

### Full matrix

Start at [XII's program 74](../artifacts/campaign12/compiler.json) on Smirnov walk 2. Try every path of length at most two of the signed two-slot edits. Indices always refer to the current host. [The compiler](thirteen/compiler.py) checks 307 paths, 149 distinct ordered hosts and 266 stage problems. The hosts also remain distinct under sorting and sign normalization. There are 113 hosts absent from both earlier searches by this test.

Use the same finite alphabets as XII. Solve with the original IX forest, a new fit and the combined alphabet with extra forms. The largest pooled search visited 502 states. The fixed forest already attains the pooled total on every host. The program check evaluates all 81 ordered matrix-unit pairs, including the transposed final circuit. The [archive](../artifacts/campaign13/compiler.json) stores paths and signed circuits. Eleven hosts attain **66**. The first shortest path is edit 8, host 105. Its stage costs are $20+16+30$. Host 111 attains the same split by edits 8 and 14, or 12 and 8.

From all eleven minima, [continue](../artifacts/campaign13/follow.json) through two more edits. The 3,217 paths yield 838 distinct hosts. Close 1,229 distinct stage problems in the fixed alphabet, verify every program and refit the selected winner. There are 38 ties at 66, with no 65. This is a finite search result.

### Partial outputs

For each request, drop products with no requested output coefficient. Restrict the input letters to those used and the back map to the requested coordinates. Rebuild the three signed subform circuits, transposing the last. Count products plus additions with unit weights. Check the exact linear maps and use the original bilinear identity on the retained coordinates. This procedure keeps the host's decomposition. It does not optimize the product count over arbitrary decompositions.

The [6,212 distinct stage problems](../artifacts/campaign13/partial.json) serve all 511 requests on each of the eleven minima and on XII's root. The `work` arrays use increasing request mask, starting at one. Rows give three stage indices, live products, pruned price and resynthesized price. `sliced` gives the letter and term order.

| Strategy | Sum over requests |
|---|---:|
| Best pruned program per request from XII | 30,973 |
| Best pruned program per request from all 149 here | 30,292 |
| Host 105, pruned | 31,160 |
| Host 105, rebuilt | 29,536 |
| Host 111, pruned | 30,584 |
| Host 111, rebuilt | **29,280** |

Host 111 rebuilt matches the pointwise minimum among the eleven on every mask. It beats its own pruned price on 449, beats the 149-host pruned minimum on 421 and ties it on 90. The decision to use this host can therefore be fixed in advance for this rebuilt menu. The request still selects a circuit. The full request costs 89 nodes. At unit cost the ordinary entrywise algorithm using $3|R|$ products and $2|R|$ additions is cheaper on every mask. Charging a product as 16 additions gives four strict wins for 111, and charging 32 gives fourteen. Only 31 requests use strictly fewer products than entrywise evaluation.

Load the executable signed circuits once. The result is a tuple in increasing bit order, with row-major inputs and output indices. The runtime test checks all 41,391 combinations of masks and ordered matrix-unit pairs.

```python
from composition.campaign13 import ARCHIVE
from composition.thirteen.compiler import selected

multiply = selected(ARCHIVE)
identity = (1, 0, 0, 0, 1, 0, 0, 0, 1)
assert multiply(identity, tuple(range(9)), 0b100010001) == (0, 4, 8)
```

### Does the earlier message transfer?

[Repeat](thirteen/labels.py) the [program 74 control](campaign13_labels.md#4-a-transfer-test-on-campaign-xii) and freeze the count of requested entries 5 and 6. Use **only** the 113 fresh hosts as the pruned menu. Refit the reference by minimum full price, breaking ties by shortest path and then lexicographic path. Host 105 becomes local ID 70. The [archive](../artifacts/campaign13/labels.json) maps local IDs to global IDs.

The sender knows the request. The receiver has its size and the specified summary of the reference cones. Within one summary fibre the minimum alphabet is the number of distinct first decisions, or the minimum size of a hitting set of optimal-host sets if ties are free. The same symbols can be reused across fibres, so take the maximum. All prices are exact unions of dependencies, including product nodes.

| Supplied information | Fibres | Largest | First cheapest ID | Any cheapest ID |
|---|---:|---:|---:|---:|
| Size | 9 | 126 | 12 | 5 |
| Size and reference price | 150 | 12 | 8 | 4 |
| Totals through pairs | 477 | 3 | 3 | 2 |
| Totals through triples | 497 | 3 | 3 | 2 |
| Through triples plus frozen count | 507 | 2 | 2 | 2 |
| Totals at every order | 497 | 3 | 3 | 2 |
| Intersection sizes by position within the request | 507 | 2 | 2 | 1 |

The old count leaves four pairs of indistinguishable masks, $(4,8),(42,161),(48,192),(177,202)$. At least one requires different choices even with ties free. **Request bit zero** together with triple totals suffices for any optimum. The dispatch has 504 entries and uses twelve hosts. The first-ID rule needs three states with arbitrary coding. No linear trit works. Enumerate coefficients modulo two and three in increasing support, using the invariance under adding a constant because size is supplied. The linear residue $r_3+r_4+2r_5\bmod 4$ works, giving 511 entries and thirteen hosts. This restricted linear solution uses one more state than an arbitrary code.

[Median times](../artifacts/campaign13/labels-seconds.json) for all 511 lookups were about 46 microseconds for raw masks, 48–52 microseconds with summary keys supplied and 12 milliseconds including the direct construction of summaries and labels. Both rules incur exactly 30,292 arithmetic nodes across all requests. The lookup experiment excludes offline fitting. The label bounds apply to the stated decision interface. No wire bound is charged to an arithmetic circuit without a requirement to reproduce that decision.

## B. Closing extra overlaps

[Constructor](thirteen/transport.py) · [Frames, collapse counts and edge lists](../artifacts/campaign13/transport.json)

For each of XII's twelve minimal cycle conflicts take the vertices and every available overlap between them. Nine cycles have extra edges. Enumerate **all connected spanning subgraphs** of these induced graphs. This includes deleting cycle edges and adding chords. Simply adding constraints to the original conflict always fails.

| Edges beyond a tree | Connected | Local section | Flat product section |
|---:|---:|---:|---:|
| 0 | 1,434 | 912 | 912 |
| 1 | 2,200 | 796 | 764 |
| 2 | 1,778 | 319 | 306 |
| 3 | 959 | 80 | 79 |
| 4 | 360 | 13 | 13 |
| 5 | 91 | 1 | 1 |
| 6 or 7 | 15 | 0 | 0 |
| Total | 6,837 | 2,121 | 2,075 |

A section chooses a product covector of reading one in each fibre. On an edge the chosen points must coincide or both be outside the common subspace. For a fixed local choice, quotient the direct sum of fibres by all overlap identifications and by the differences between chosen points. A flat system of frames sends the choices to a common first coordinate and induces a linear map out of this quotient. Every individual fibre must still inject. Failure is conclusive.

For positives, choose a common projection with prescribed reading, invert on each fibre and verify rank, reading, first vector and every fixed overlap. A failed projection search cannot certify a negative. The 128 stored successes cover all their connected subgraphs. On all 46 additional failures in case 364 the quotient collapses for every local choice. In the exact enumeration one representative outside the total incident span suffices per vertex. A reading-preserving basis change fixes that span and exchanges such choices. The 172 representative sections all fail injectivity. No case is left to a random-search inference.

**Small control.** Take three independent diagonal products $a_i$ and $u=\sum a_i$, also the reading. Define the three edge vectors cyclically so $e_{i-1}+e_i=u+a_i$, starting with a disjoint rank-two vector. The fibre is $\langle u,e_{i-1},e_i\rangle$. Its only product is $a_i$. Each tree aligns these products. On the triangle the edge images would have identical consecutive sums, forcing all three edge images equal and collapsing a fibre. A flat frame with first vector $u$ exists. The archive verifies the product lists, trees and control.

## C. Fourteen-slot substitution

[First pass](thirteen/sweep.cpp) · [Projected classes](thirteen/matrix.cpp) · [Rank-eight replay](thirteen/planes.cpp) · [Combined counts](../artifacts/campaign13/coverage.json)

### Rank-nine census

Work over $\mathbb F_2$ on the same thirteen hosts and all $\binom{23}{14}$ masks per host. A replacement by thirteen products requires a thirteen-term cover on every cut. Reproduce [XII's internal-span test](campaign12.md#c-fourteen-slot-substitution) and the population of each stratum. On the surviving rank-nine masks enumerate the actual internal products in each cut. A basis of their span may contain sums of products, so only project factors of verified rank-one points. A cover can include any such point by basis exchange. Killing either factor leaves budget twelve. Test the other rank-nine cuts using [XI's quotient tests](eleven/cover.cpp).

On remaining masks, use the fact that possible directions must span each active leg. For each rank-nine cut $W$ and each of its two matrix legs, try active directions until the accepted ones span or all candidates outside their span fail. Accept a direction conservatively when the slice rank falls. Otherwise the projection is injective on $W$. Its points of rank at most two come from the old low points and exactly those rank-three matrices whose relevant factor span contains the direction. Each triple enters at just seven directions. This makes the test feasible across the population.

In a twelve-point independent rank-one cover of the projected space, the quotient by that space has dimension three. A shorter cover can be extended to twelve independent products. At most seven nonzero labels occur. Taking every internal point of the cover and differences within each external class gives at least five independent low-rank directions. This proves the first test.

For a stronger test let $u$ be the dimension spanned by all internal points. Catalogue the decompositions of every rank-two point outside this span into a pair of products. For each nonzero quotient label $q$ let $g_q$ count independent pair differences modulo the internal span, and retain only productive labels with positive gain. If the cover uses $k$ productive labels, then
$$
 5\le u+k+\sum_{q}(g_q-1).
$$
The sum over the full catalogue is an upper allowance. If at least five labels are needed, their binary plane must contain two complete lines among them. Indeed removing two of seven points destroys at most five of seven lines. If at least four are needed there must be a triangle or four distinct labels summing to zero. Test these necessary conditions by pair sums. Allow catalogues larger than 24 to pass this last check, and pass when three productive labels could already suffice. These relaxations only weaken exclusions.

| Largest rank nine | Excluded at this step | Still open |
|---|---:|---:|
| Population | 0 | 10,597,083 |
| XII internal-span test | 6,653,086 | 3,943,997 |
| Forced single projections | 3,538,390 | 405,607 |
| Projected class and spanning tests | 43,493 | 362,114 |
| Remaining XII sample exclusions | 120 | 361,994 |

The projected tests inspect 52,120,883 directions. They exclude 38,844 of 194,114 masks without internal points and 4,649 of 211,493 with internal points. At rank eight the earlier 49 first-pass and 3,320 additional sample exclusions leave 23,018. Combining the strata excludes **10,238,458 of 10,623,470** (96.38%), an increase of 3,580,714 over XII. There are 385,012 open windows.

The [sweep](../artifacts/campaign13/sweep.json) stores residual masks by presence of internal points. The [next pass](../artifacts/campaign13/matrix.json) stores the remaining masks before crediting old samples and reports exclusions by position of the failing cut. The [coverage join](thirteen/matrix.py) credits each host and mask only once. An unresolved mask is a candidate for further screening. No decomposition is inferred from survival.

### Rank-eight cache

Replay the [456 difficult cases](../artifacts/campaign13/planes.json) without internal points, preserving the earlier traversal. Every first budget-twelve check is vacuous at rank eight. At the second projection on the same leg, the representative $w$ has zero at the pivot of $v$. Key the kernel by the leg and the smallest and largest members of $\{v,w,v+w\}$. Successive least-bit reductions kill that plane and leave the complement with both pivot coordinates zero, independent of order. Cross-leg projections commute, so use the sorted pair of leg-direction records.

| Kind | Calls | Distinct kernels |
|---|---:|---:|
| Same leg | 13,718,733 | 4,807,927 |
| Different legs | 37,009 | 36,503 |
| Both | 13,755,742 | 4,844,430 |

The old full-tensor cache had exactly 4,844,430 distinct second tensors as well. A kernel key avoids materializing repeated tensors. It saves **zero additional distinct tests** here. All 456 cases fail the second spanning check. First-direction counts, 13,740,249 nested spanning directions, 54,440,317 extension probes and 14,341,676 plane tests agree with XII. Calls also include forced projections. The archive row order is mask, reason, first directions, nested spanning directions, probes, plane tests, same-leg calls and keys, mixed calls and keys, distinct tensors.


## D. An extra Walsh interface form

[Search](thirteen/walsh.py) · [Two executable witnesses](../artifacts/campaign13/walsh.json)

Allow one genuinely absent raw interface form. Compute it by one signed sum, difference, doubling or exact halving of available wires. Both Walsh suffixes may use the result. The raw schedules themselves stay fixed internally. This tests an extra value at their boundary. Rewriting arbitrary internal gates or mixing the two input halves before the interface remains open.

For a pair of suffix plans charge one raw producer to each suffix. The union of their requirements on each producer costs at least the subset used by its assigned suffix. Any 55 would therefore need an individual score at most 27. The unchanged side is bounded by [XII](campaign12.md). For the augmented side, charge at least one operation per distinct noninput interface value. Above 30, discard the boundary. Otherwise intersect producer sets, allowing exactly one value absent and reachable in one gate. For every feasible producer take the cheapest union of the parents' dependencies with those of all other required wires, plus the new gate.

The 242 schedules give 350,457 boundaries. Of these 288,887 meet the relaxed cutoff, with 6,955,844 augmented matches. Among those, 7,924 improve on the best ordinary prefix for their boundary. The minimum individual score stays 28. A verified 56 uses the extra form on a live path. The second witness improves a side from 31 to 30. Prices exclude the final sixteen scale restorations, which are present in both verified circuits.

## E. Rolling checks for drift

[Streams and verifier](thirteen/execution.py) · [Node counts](../artifacts/campaign13/execution.json) · [Timing components](../artifacts/campaign13/execution-seconds.json)

Train once on sixteen inputs. Use 24 independent batches of 64, switching distribution after twelve. Before each batch, test both orders on four additional inputs. Require a 10% node saving to select the learned order. Compare staying frozen, validating once and rolling validation. Charge both full training passes and the fourteen tests per training example, 5,952 nodes in all. Charge both validation passes on every block used by the policy. Verify against direct constraints and check disjointness. Timing totals combine median training and paired replay times. Input generation and independent verification are outside those totals.

| Before and after | Frozen | Validate once | Rolling |
|---|---:|---:|---:|
| Late to box | 48,384 | 46,212 | 37,584 |
| Late throughout | 84,480 | 46,212 | 53,664 |
| Shift to box | 31,488 | 21,484 | 22,704 |
| Shift throughout | 50,688 | 21,484 | 25,440 |
| Box to late | 48,384 | 54,400 | 63,552 |
| Mixed throughout, 256 bits | 48,581 | 34,301 | 39,137 |
| Mixed throughout, 1,024 bits | 46,892 | 39,588 | 44,783 |

The first five rows apply at both widths. Late-to-box switches back immediately. Rolling costs about 45 and 50 ms against frozen times of 46 and 48 ms at the two widths. Validate once wins on the stationary late and shift streams. An order trained on box inputs never qualifies under the reverse drift. Monitoring cannot supply a missing good alternative.

The [forward yield check](../artifacts/campaign13/primes.json) freezes XII's union shortlist from start 496. At starts 528 and 560 the frozen quartic counts are 106 and 78 against 107 and 92 with refreshed union. The quintic counts are 99 and 92 against 93 and 86. All shortlists use the same verifier with independent segmented confirmation. The direction of the change differs by degree.

## Next experiments

1. Test whether the host-111 advantage over the other ten rebuilt programs follows from a structural dominance relation. Include product cost explicitly in selection.
2. Minimize the 46 extra transport obstructions by vertices as well as edges. Test whether fibre injectivity can ever hold with no common finite-field frame.
3. On the surviving fourteen-slot masks, try joint restrictions on productive quotient classes before repeating more expensive projections.
4. Allow the extra Walsh form to feed earlier raw gates. On validation streams, compare intermittent probes with the per-batch cost.
5. Probe the two small digit duals on different route sections. For RDIC, learn extra rows from missed perturbations with a separate held-out base family.
6. Close the middle allowances for two unmarked copies. In Fox H, test the product argument after adding a fifth mode. Keep labelled defects whenever the query can restrict the chart set.

## Reproduction

Run at repository root with the archived prerequisites from XII and the [pilot](campaign13_labels.md). The panels use only Python and a C++17 compiler. The CLI writes deterministic data to standard output. Machine timings live in separate files. The long matrix runs here overlapped by host, with the second pass starting on each available file. Their wall times include different amounts of queueing. Thread counts in the standard driver are 10, 7 and 5 for sweep, matrix and planes respectively. Avoid adding concurrent timings as if they were serial costs.

```sh
d=$(mktemp -d)
cp artifacts/campaign13/label_pilot.json "$d/"
for p in compiler follow partial labels transport walsh execution primes digits rdic union fox wires planes sweep matrix coverage
do
  python -B -m composition.campaign13 "$p" --inputs "$d" \
    --seconds "$d/$p-seconds.json" > "$d/$p.json" || exit 1
done
python -B -m unittest -v test_composition13 test_label_pilot test_composition12
```

The tests use the checked-in archives, verify the certificates and run positive controls. Running the panels regenerates the large searches. The prior [history and direction controls](label_pilot.py) remain independently reproducible.
