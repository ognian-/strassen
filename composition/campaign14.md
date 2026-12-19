# Campaign XIV · What keeping a direction costs

19 December 2026 · [Campaign XIII](campaign13.md) · [Direction-copying contribution and assessment](campaign14_wires.md) · [Mathematical results](campaign14_math.md) · [Driver](campaign14.py) · [Archive](../artifacts/campaign14) · [Tests](../test_composition14.py)

**Keeping the original direction attached to an external record costs no additional wire states for the unmarked grid or any balanced split, even across copies.** An uneven split can change the answer from 18 to 35. Of all 4,537,567,650 balanced splits, exactly 30 still need a second state at allowance one. The [proofs](campaign14_math.md) also give the separate and fused rates at every allowance per copy.

| Line | Outcome |
|---|---|
| A · Compiler | 41 programs with 23 products and 66 additions. Host 111 dominates stage by stage on all 511 nonempty requests |
| B · Transport | Five minimal obstructions account for 46 nonflat cases. An independent example separates injectivity from a simultaneous binary frame |
| C · Binary rank | 12,952 new exclusions. 372,060 of the original 10,623,470 fourteen-slot windows remain open |
| D · Walsh | 56 remains sharp even with multiple live uses of a new form inside a raw schedule |
| E · Execution | Intermittent validation costs 439,442 nodes, against 452,036 once and 486,543 every batch. Two forward yield windows checked |
| [F · Digits](campaign14_math.md#f-moving-the-short-duals) | Both short duals survive all changes of route section. Stale direction coordinates fail in 53 of 318 checks |
| [G · RDIC and directions](campaign14_math.md) | 4,008 of 4,847 held-out failures certified. Five possible joint profiles on balanced halves. Full allowance-rate curves and integer decoders |
| [H · Fox H](campaign14_math.md#h-five-positive-modes) | Three orders recover product weights on five modes. Two suffice with one extra scalar |
| [I · Set unions](campaign14_math.md#i-restricted-inclusionexclusion) | 146 signed terms plus neutral masks recover 30,720 restricted errors. Twenty panels have a restricted error despite a zero full-set error |

## A. Pricing partial matrix multiplication

[Search and certification](fourteen/compiler.py) · [Reachable hosts](../artifacts/campaign14/search.json) · [Partial prices](../artifacts/campaign14/compiler.json)

Continue from all 38 minima of XIII through every sequence of at most two signed edits. The search stores the first path to each ordered host. Use the fixed IX forest for the 2,184 distinct stage problems and verify all 1,579 assembled programs on matrix units. Refit the selected minimum as a control. The addition counts 66 through 70 occur respectively 41, 138, 382, 577 and 441 times. The three new ties enter the partial comparison. No 65 appears in this neighborhood.

Number the first 38 by the order of XIII's follow-up minima and append the new ties in search order. XIII host 111 is index 4. For every nonempty output mask, slice the host, rebuild both input circuits and transpose the rebuilt output circuit as in [XIII](campaign13.md#partial-outputs). There are 12,285 distinct stage problems. The earlier eleven ledgers agree exactly.

### A support inclusion and a finite price certificate

Write $(P,L,R,B)$ for the number of products and the three addition counts. Match the 23 product slots of host 111 to each rival. Use the identity unless the rival's output support at slot 22 is mask 192. In that case exchange slots 10 and 22, indexing from zero. **Every matched output support contains the original support.** Thus any live product remains live under this matching, for any request.

For the addition counts use the actual stage solves. The archive gives host 111's 511 vectors and, for each rival, disjoint cubes `[on, off, delta]`. A cube applies if all bits of `on` are requested and none of `off` are. Omitted entries have zero excess. Across 523 cubes only fourteen nonzero vectors occur. They satisfy
$$
 \Delta P\ge 0,\qquad \Delta L\ge\Delta P,\qquad
 \Delta R=0,\qquad \Delta B\ge\Delta P .
$$
For example host 105 pays $(1,1,0,1)$ on `[1,192]` and $(0,0,0,1)$ on `[129,64]`. These are its only penalties. The total excess at product price $c\ge0$ is at least $(c+2)\Delta P$. Indices 4, 24, 26, 28, 29, 30, 32 and 33 tie throughout. The addition inequalities are certified for the rebuilt circuits. Support inclusion alone only proves the product inequality.

Compare also with direct three-term dots, at price $(3c+2)|M|$ on requested set $M$. The archive gives the complete lower envelope including tied programs, with rational endpoints. At full output the breakpoint is $c=12$, from $23c+66=27c+18$.

| Product price | Host 111 total | Direct total | Cheaper choice per mask | Strict wins over direct |
|---:|---:|---:|---:|---:|
| 1 | 29,280 | 11,520 | 11,520 | 0 |
| 12 | 119,040 | 87,552 | 87,552 | 0 |
| 16 | 151,680 | 115,200 | 115,171 | 4 |
| 32 | 282,240 | 225,792 | 225,331 | 14 |
| 64 | 543,360 | 446,976 | 445,066 | 31 |

The selection problem for these prices reduces to one rebuilt program and direct evaluation. This comparison excludes hybrids that compute some requested entries directly and share intermediate values with the remainder.

## B. Minimal transport obstructions

[Deletion search](fourteen/transport.py) · [Graphs, failures and frames](../artifacts/campaign14/transport.json)

Start with the 46 extra locally feasible, nonflat overlap graphs of case 364 in XIII. Recursively delete edges, removing isolated vertices. A flat section restricts to every subgraph, so stop descending on a checked frame. In a negative case, for every representative of the locally feasible sections, the common quotient loses dimension on some fibre. The program treats an unsuccessful random frame search without a collapse as inconclusive and aborts in that event. All 520 nonempty graphs visited were decided. Check vertex deletion separately at each minimum.

| Edge mask in archived order | Cycle in original vertex numbers | Additional edge |
|---:|---|---|
| 10886 | 0, 2, 8, 7, 6, 3, 0 | |
| 11157 | 0, 1, 2, 8, 7, 6, 3, 0 | 3–5 |
| 11200 | 2, 5, 3, 6, 7, 8, 2 | |
| 11532 | 0, 3, 5, 8, 7, 6, 0 | |
| 12837 | 0, 1, 7, 8, 6, 3, 0 | |

In 11157 the pendant edge is essential. Discarding all leaves before testing a cycle would lose this case.

### An injective quotient without compatible frames

Use binary $4\times4\times4$ coordinates. Let $s=e_{000}$ and let $a,c,d$ be $e_{11k}+e_{22k}$ for $k=1,2,3$ respectively. Read the coefficient of $s$. Adjoin $s$ to each of the four planes
$$
 \langle a,c\rangle,\quad \langle a,d\rangle,\quad
 \langle a,c+d\rangle,\quad \langle c,d\rangle.
$$
Only $s$ is a nonzero product in each fibre, as the coordinate blocks or direct enumeration show. Require agreement on $s$ everywhere, on $a$ along the first three vertices in order, and on $c,d,c+d$ respectively from these vertices to the last. These are the full intersections on the five selected edges. The ambient inclusions respect every identification, so the resulting common quotient is injective on each fibre.

If frames existed, fix the last plane as the coordinate plane with $c,d$ its two basis vectors. The common coordinate of $a$ must avoid all three lines through $c,d,c+d$. These exhaust the nonzero binary vectors. Over a larger field $(1,t)$ works for $t\notin\{0,1\}$. Every single-edge deletion has a checked binary frame. Thus the collapse test can miss a genuine field-size obstruction.

## C. Joint quotient classes in fourteen slots

[Projection filter](fourteen/matrix.cpp) · [Population join](fourteen/matrix.py) · [Newly excluded masks](../artifacts/campaign14/matrix.json)

Take all 361,994 open rank-nine masks after [XIII](campaign13.md#rank-nine-census), including the cross-check against the XII sample. Keep the active-leg spanning requirement. A direction that can occur in an independent rank-one cover of size thirteen leaves a cover of size at most twelve after killing that direction. If the projection drops rank, allow it. Otherwise its rank-nine image $W$ needs a cover whose classes modulo $W$ fit in a common binary space of dimension at most three.

Extend a shorter independent cover to twelve terms. At most seven nonzero quotient labels occur. Taking every internal product and all differences with a chosen representative in each occupied class gives at least $12-7=5$ independent directions in $W$. Dependencies among these vectors would lift to dependencies among the twelve products. For each nonzero productive label catalogue the entire span of its available pair differences together with the internal span. Every rank-two point is handled through its three decompositions into binary rank-one pairs. Test whether some common three-space of labels supplies rank at least five. This is a necessary relaxation since the differences can involve more products than the cover budget.

After the total low span reaches five, an internal rank of two, a single class of rank three or a pair reaching four suffices for this relaxation. Extend greedily using at most three labels in total. Otherwise each class contributes a space of dimension at most two and any two two-spaces meet. Three labels span at most four. The remaining possibilities are as follows.

* Four labels containing a line. If the line already spans four, add any gain outside that span. A line spanning three can still reach five with a disjoint two-space. Test that case explicitly.
* Four labels without a line. Their XOR must be zero, so enumerate equal pair sums and check the joint span.
* Five or more labels. Any five points of a binary projective plane contain two intersecting lines. Join their spans and include both remaining possible labels of that plane.

The direct test in [the suite](../test_composition14.py) enumerates planes generated by triples on synthetic catalogues, including the disjoint two-space case. The production search visits 42,781,411 directions and builds 24,433,054 catalogues, rejecting 18,053,546 catalogues. Counts within the search depend on early exits. The 12,952 newly excluded masks are distinct within each host.

| Population | Excluded cumulatively | Open |
|---|---:|---:|
| Through XIII | 10,238,458 | 385,012 |
| Through XIV | **10,251,410** | **372,060** |

The remainder is 349,042 rank-nine and 23,018 rank-eight masks. Rank eight is carried forward unchanged. The result concerns binary substitutions on the thirteen hosts. No cover is inferred for an open mask.

## D. Feeding a new Walsh form back into raw gates

[Search](fourteen/walsh.cpp) · [Circuit replay](fourteen/walsh.py) · [Witnesses](../artifacts/campaign14/walsh.json)

Use the same 242 raw schedules and 350,457 suffix boundaries as XIII. Generate one absent form up to sign by a sum, difference, doubling or exact half. Reverse every such equation to enumerate recipes for original gates that use this form. Choose any subset of replacements with at most one recipe per gate. Keep the new gate's parents unchanged, since using their child would create a cycle. Topologically reorder the resulting graph and price only live dependencies.

For a fixed producer group requests by required noninput mask and at most one missing form. Keep the cheapest tail per group. Discard requests whose tail plus the number of required noninputs exceeds 30. Each of the two assigned producer and suffix pairs lower-bounds its own contribution to the total as in [XIII](campaign13.md#d-an-extra-walsh-interface-form). A 55 would require at least one pair costing at most 27.

The search generated 361,823 augmented recipes and rejected 246,256 cyclic ones. Including the 242 original schedules leaves 115,809 variants. Across 220,735,220 live evaluations the minimum is 28. Replaying a winning circuit with the new form feeding **two** original gates gives 56, including when only one arm is augmented. The final sixteen scale restorations are checked and excluded from the price. Two new forms or mixed input halves would enlarge this model.

## E. Intermittent validation and forward yields

[Policies](fourteen/execution.py) · [Streams](../artifacts/campaign14/execution.json) · [Paired timings](../artifacts/campaign14/execution-seconds.json) · [Forward checks](../artifacts/campaign14/primes.json)

Select one probe interval on the twelve archived XIII streams, then use it at phase zero on twelve fresh streams with seeds 14101 through 14112. Keep the two widths and six distribution pairs. Switch after 9, 14, 10, 15, 11 or 16 batches in rotation. Train on sixteen observations, charge both training passes, and price both policies on four additional observations at each probe. The first probe is mandatory for each adaptive policy. Apply the 10% node-saving rule until the next probe. Each of the 24 batches contains 64 fresh inputs. Check every answer against the direct constraints.

| Probe interval | XIII selection total | Fresh total |
|---|---:|---:|
| First batch only | 453,473 | 452,036 |
| Every batch | 489,808 | 486,543 |
| 2 | 454,989 | 453,241 |
| 3 | 443,674 | 442,193 |
| 4 | 437,434 | 440,861 |
| 5 | 441,999 | **436,150** |
| 6 | 431,787 | 437,398 |
| 8 | 438,667 | 437,456 |
| 12, selected | **425,881** | 439,442 |

The frozen total is 623,285 on the fresh streams. The selected interval saves 12,594 nodes against one probe. Only two streams changed decisions. In the late-to-box pair the switch at batch 9 is caught at 12 and the switch at 14 is missed. The five-batch result is retrospective. The archive includes the range across probe phases per stream. Node prices and measured replay times are separate.

Freeze XIII's union shortlist from start 560. At the two subsequent starts the sixteen-constant shortlists give the following verified prime counts. The frozen list uses only preceding data. Each refreshed rule uses divisibility by primes through 31 on the current 32 inputs before verification. The archive counts trial divisions. A segmented sieve independently confirms the hits.

| Degree | Start | Frozen | Refreshed single | Pair | Union | Spectral |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 592 | 108 | 109 | 88 | 104 | 20 |
| 4 | 624 | 96 | 97 | 83 | 95 | 17 |
| 5 | 592 | 96 | 97 | 95 | 95 | 59 |
| 5 | 624 | 103 | 99 | 100 | 100 | 50 |

The frozen list beats refreshed union in all four comparisons here. These two windows do not resolve the reversal observed in XIII.

## Reproduction

Use Python 3.11 or later and a C++17 compiler at repository root with the archived prerequisites from previous campaigns. Timings are separate from the results. The byte comparisons below passed on the original machine. Floating-point curve entries can differ in their last digits across math libraries. The audit regenerates the [contribution controls](wire_powers.py) and checks them against the original archive. Run the search before the compiler, and the wires panel before rates and Fox H.

```sh
d=$(mktemp -d)
cp artifacts/campaign14/wire_powers.json "$d/"
for p in search compiler transport matrix walsh execution primes digits rdic union audit wires records rates fox
do
  python -B -m composition.campaign14 "$p" --inputs "$d" \
    --seconds "$d/$p-seconds.json" > "$d/$p.json" || exit 1
  cmp "$d/$p.json" "artifacts/campaign14/$p.json" || exit 1
done
python -B -m composition.fourteen.figure > "$d/rates.svg"
cmp "$d/rates.svg" artifacts/campaign14/rates.svg
python -B -m unittest -v test_composition14 test_wire_powers test_composition13
```

## Next experiments

1. Allow a hybrid direct and rebuilt output plan with shared input work. Test the support inclusion on the next host neighborhood.
2. Seek finite-field frame obstructions inside the original lift family. In the matrix census, charge the number of distinct rank-one points needed for each selected set of differences.
3. Test two added Walsh forms and a probe schedule with a maximum delay chosen before the next streams.
4. Transport RDIC certificates through row combinations beyond literal equality. Test compression of labelled unions on additional bases.
5. Characterize record-preserving costs for unequal partitions at intermediate allowances. Resolve whether the extra scalar in the five-mode product theorem is necessary.
