# Campaign XXII · Frames, trees and signed programs

20 December 2026 · [Results and next tests](campaign22.md) · [Choices frozen before scoring](twentytwo/protocol.md) · [Tests](../test_composition22.py)

## Transport and lift loss

[Driver](twentytwo/transport.py) · [Elimination](twentytwo/transport.cpp) · [All labelled graphs](../artifacts/campaign22/transport.json)

Use the original nine fibres of dimension 18 and their 18 named overlaps of dimension 15 on each lift. Preserve the ambient reading and original product options from XII. Connected cyclic graphs on eight vertices cannot delete seven of the fourteen induced edges. The three nonempty menus contain 17,973, 17,721 and 28,296 graphs respectively on each lift.

| Lift | Vertices / deletions | No local section | All sections collapse | Both outcomes | All sections lift | Individual lifts | Individual collapses |
|---|---|---:|---:|---:|---:|---:|---:|
| 107 | 8 / 6 | 10,122 | 252 | 1 | 7,598 | 136,927 | 1,188 |
| 107 | 9 / 6 | 16,555 | 116 | 0 | 1,050 | 16,110 | 464 |
| 107 | 9 / 7 | 24,580 | 352 | 0 | 3,364 | 52,226 | 1,500 |
| 364 | 8 / 6 | 10,041 | 333 | 404 | 7,195 | 184,480 | 9,192 |
| 364 | 9 / 6 | 16,569 | 132 | 118 | 902 | 16,994 | 2,424 |
| 364 | 9 / 7 | 24,642 | 424 | 377 | 2,853 | 58,288 | 7,988 |

**The two rules.** For VIII, align both complements using the prescribed reading and identify matching basis elements. Quotient the direct sum of the active fibres by the full edge maps. Along a spanning tree the quotient has dimension 18. Extra chords preserve dimension exactly when their transports agree. Every graph loses dimension, with ranges 5–16 and 5–15. The second rule permits choosing all the frames jointly, fixing the actual overlap pointwise. It also requires a product as the common first vector.

As in XIII, retain one product outside the span of incident overlaps when there are several. A reading-preserving basis change fixing that span carries any such choice to any other. For each reduced local section identify the edge overlaps and section vectors in the direct sum. Loss of injectivity of even one fibre precludes any solution. Otherwise the search builds a projection with the reading as first row and 17 further rows vanishing on the section. Each accepted row increases rank on every fibre. The program aborts on exhausted attempts, so no search failure is counted as a proof of collapse. Every case was decided.

Rows are `[vertex bits, edge bits, VIII dimension, section codes…]`. The absolute code minus one has four bits per original vertex for the index in its option list. Positive means a verified frame, negative means loss of injectivity. Starting with that word $w$, seed the projection by $2^{18}w+$ edge mask. Empty lists mean no local section. The Python check uses ambient vectors, the older section enumerator, independent elimination and a spanning-tree transport with chord differences. It archives frames, collapse representatives or a deletion-minimal unsatisfiable core for every occurring reason and menu. A graph may have good and bad choices even after removal of all redundant outside representatives.

### A new obstruction from products

[Data](../artifacts/campaign22/lifts.json) · [Generation](twentytwo/lifts.py) · [Digit systems](obstruction.py)

Draw 1,536 five-term binary sums on $4\times4\times4$ with seed 22042. Use the actual 0/1 entries of the resulting tensor as the integer target. There are 523 with every cut of rank four. Retain the 272 with binary minimum five, two through twelve presentations and derivative nullity at most fourteen per presentation. Freeze zero coordinates in one experiment and allow them to move in the other.

In each minimum all slots reduce to nonzero terms. Unit rescaling fixes one odd coordinate of each of the first two factors in every term. Exhaust the remaining affine corrections modulo four. At the next digit evaluate every product again and solve the actual linear correction system modulo two. For a failed step the archived dual has zero dot product with every column and dot product one with the residual. Gauge normalization discards no lift.

| Outcome | Cases | First trial | Normalized candidates modulo four in this trial | Of these extensible modulo eight |
|---|---:|---:|---:|---:|
| No movable first lift | 151 | 6 | 0 | 0 |
| First lift but no second on any presentation | 4 | 61 | 4 | 0 |
| Movement necessary to reach eight | 25 | 115 | 12 | 12 |
| Both models succeed | 92 | 7 | 12 | 12 |

Trial 186 has 40 movable first lifts and only 12 survive. Some presentations have no continuation at all. The case records keep the seed terms, every binary presentation, correction indices, dual supports and successful addresses. Counts at eight refer to extensible initial words, so they do not multiply by next-digit kernel sizes.

### Varying the retained subspace

On each of trials 2 and 9 repeat the original eight-fibre experiment. Then cut each of the four 18-dimensional fibres in turn by the first nontrivial independent coordinate hyperplane, keeping the reading nonzero and rebuilding every overlap from the augmented columns. The retained rank is always 17. Try projection seeds 2200 through 2223 and keep successful common projections. Exhaustion of one greedy search is inconclusive.

For a fixed projection the inverse on a large fibre chooses a hyperplane transverse to its lost line. Each incident overlap costs zero if contained, one otherwise. Maximize the number contained by enumerating their subsets. Dropping transversality gives a lower bound valid even when moving the projection. Repeat on each fibre and add the directed losses. The interval closes on all ten panels.

| Trial | Cut indices, original first | Successful searches | Least greedy loss | Best inverse with movable projection = lower bound |
|---|---|---|---|---|
| 2 | original, 1, 4, 5, 7 | 17, 13, 12, 14, 15 | 13, 10, 10, 9, 10 | 8, 6, 6, 6, 6 |
| 9 | original, 0, 1, 3, 4 | 19, 16, 18, 15, 17 | 12, 9, 9, 9, 9 | 8, 4, 6, 6, 4 |

For the distinction between changing a proof and changing a packing decision see the [address control](campaign22_digits.md#a-lost-proof-and-a-changed-decision).

## Restoring a deleted clade

[Repair](twentytwo/rotations.cpp) · [Face witnesses](twentytwo/faces_tree.cpp) · [Checks and orders](twentytwo/rotations.py) · [Archive](../artifacts/campaign22/rotations.json)

On the $2^{15}$ signed masks modulo complement use the move clades of each 16-leaf tree. For each of seven nonempty terminal subsets of $\{0,p,q\}$ retain **all** tight descending edges and splits. Delete the changing clade. In increasing subset size and increasing old distance, a state keeps its old price precisely when it is a terminal at zero, has a surviving tight descending edge, or has a tight split with both old prices retained. This is induction on distance for edges and on subset size for splits. Deletion can only increase prices. Seed invalid states with repaired split prices and boundary distances, then close by unit-weight buckets. Compare all seven arrays and every tight choice with a cold solution of the common graph. Stored edge positions distinguish different clade addresses even when moves agree modulo complement.

For each rotation and each of 2,450 legal fourth terminals, compare both endpoint prices to the price using only common clades. At equal price there is a common executable optimum exactly when this third price also agrees. A common tree means the same signed clade operations on both sides. A canonical backtrack can change even if another optimum is shared.

| Panel | Rotations | Changed price | Same price, no common tree | Same price and common tree |
|---|---:|---:|---:|---:|
| Original | 448 | 162,386 | 3,254 | 931,960 |
| New shapes | 36 | 4,582 | 21 | 83,597 |

On the original two deletions per rotation 8,430,464 state prices were invalidated. We retained 1,193,630,990 tight choices, removed 39,462,353 edge choices and 486,290 splits, and added 33,934,889 edges and 310,473 splits. Across both panels the two repairs took 7.01 aggregate seconds, saving the ties took 7.53 and one common cold solve took 15.96. These times exclude constructing endpoint tables. The strongest comparison reuses the saved choices.

In each available class retrieve a complete witness, root at zero, and check every signed form on all sixteen coordinates. For the new pentagon and square take four terminal pairs each. Keep the same fourth terminal all the way around each face and also solve on the intersection of **all** boundary clades. On the third square 1,433 fourth terminals have a constant price, 16 without a common tree. At terminal 9404 every boundary price is 11 and the joint price is 12. The other seven faces have no constant-price failure. The [path calculation](campaign22_digits.md#work2-attachments-and-harmonic-projection) separately tests the actual attached relations.

### Gamma readings on the recovered trees

[Gamma calculation](twentytwo/angles.py) · [713 parameter sets](../artifacts/campaign22/angles.json)

Use 1,064 representatives, one per occurring class per rotation, without weighting by the class sizes. The four cones are for $0,p,q,z$. Each contains the root expansion and all precomputed clades plus the signed moves on its rooted path. Use the two cone sizes as shapes and the size of their intersection as the common Gamma shape. The two oriented triangles are 012 and 013. Evaluate the exact rising-factorial pairing at heights 2, 4, 8 and dimensions 4, 7, 13. Padding adds shared unit coordinates. Compare independent draws with the observed marginals and the exchangeable independent and fully shared controls.

| Representative class | Count | Mean squared cosine at (4,2) | At (7,4) | At (13,8) | Independent (4,2) |
|---|---:|---:|---:|---:|---:|
| Price changes | 463 | .08952 | .08923 | .08885 | .12842 |
| Forced tree turnover at equal price | 117 | .09839 | .09784 | .09703 | .13939 |
| Common optimum possible | 484 | .09596 | .09600 | .09605 | .09373 |

In the last group the chosen move sets coincide in 352 cases. The exchangeable independent value is $1/9$ throughout. Fully shared identical inputs give zero norm on every tested triangle, recorded as null. They are excluded from angle means. A difference of means is descriptive, with no pruning implication.

## Three four-product dots

[Screen and signed programs](twentytwo/compiler.py) · [Archive](../artifacts/campaign22/compiler.json)

Use all 41 XIX hosts, every nonempty retained core and each choice of three different missing outputs. For each selected dot use all 3,546 four-product ternary identities in XXI. This gives
$$
 41\binom93(2^6-1)=216\,972
$$
core choices and 9,674,307,469,082,592 addressed triples. They can be screened without synthesizing every triple.

A nonzero left factor of a dot identifies the output row. A nonzero right factor identifies its column. Consequently new dots at distinct outputs cannot share a whole product with one another. They can share input forms and hit core products. Index each possible hit by its core output support. For each dot maximize the number of retained products it hits. The sum is an attainable upper limit on the saving in products. The numbers of core choices saving zero through five are 54,996, 74,441, 52,385, 25,622, 8,023 and 1,505.

If $n$ products serve $m$ outputs the output stage needs at least $n-m$ plus the number of distinct nonunit core coefficient rows up to sign. Transposition gives the $n-m$ term and restricting the new rows to the old outputs preserves every old distinct nonunit target. Also charge each nonunit core input form once on its axis. As $n$ grows this lower bound increases while the additions needed to beat the old envelope at a nonnegative product price cannot increase. At even the smallest attainable $n$ every core choice fails the strict improvement test. This extends XXI's negative result on the single and selected double menus. It leaves equality on an existing supporting line possible.

Rebuild a signed program for each saving from zero through five. Use the joint input synthesizer and the transposed signed output circuit. Verify all 81 ordered matrix-unit pairs. The five-saving example has core 33, output mask 117, 19 products, 45 additions, peak 31 live addresses including inputs, and 37 cancelling coefficient pairs before summing equal cells. Peak counts last-use reuse. Paths index the quadruple library starting at zero.

## Which decisions survive arbitrary edits?

[Dispatch](twentytwo/dispatch.py) · [Exact continuation check](twentytwo/fold.py) · [All masks](../artifacts/campaign22/dispatch.json) · [Separating words](../artifacts/campaign22/fold.json)

Return to all 149 signed XIII hosts. Build their dependency cones and check the full ordered bilinear identity on every host. For each of the 511 nonempty requests compare the price of retaining just the required subprogram. At equal unit prices host 111 minimizes total fixed-host cost at 30,584. Selecting per request costs 30,292. Five hosts are necessary and sufficient in a joint menu for that optimum.

With just the size and sums of the reference intersections up to order $d$, group requests and solve the hitting problem separately within each group. Here the last column asks for the exact requested signed output list, including its labels.

| Available orders | Groups | Any optimum, alphabet | First optimum, alphabet | Exact labelled request, alphabet |
|---|---:|---:|---:|---:|
| Size only | 9 | 5 | 12 | 126 |
| Through one | 165 | 4 | 7 | 9 |
| Through two | 478 | 2 | 2 | 2 |
| Through three or all nine totals | 500 | 2 | 2 | 2 |

The edit run flips one bit at a time through all masks in Gray order. Update the first three intersection totals, decode with the side symbol and re-evaluate the pruned signed result. Building prices and menus took 82 and 50 milliseconds. Direct lookup for the 511 decisions took a median 29 microseconds, incremental triple totals with the supplied side bit 2.94 milliseconds.

### Exact minimum after insertions, clearings and toggles

Add the empty mask with every host valid, choosing the first on a deterministic tie. For masks $x,y$ merged in one deterministic state the difference $d=x\oplus y$ must satisfy
$$
 \mathrm{Opt}(z)\cap\mathrm{Opt}(z\oplus d)\ne\varnothing \qquad\text{for every }z.
$$
Apply the same toggle word $x\oplus z$ to both. The archive supplies a blocking $z$ for each failed difference. On the unit panel the possible differences are exactly all submasks of 22, i.e. the three bits with weights 2, 4 and 16. Thus at least 64 states are necessary. Pairwise compatibility alone would be insufficient. Directly intersect the optimal sets over each entire eight-member class. Every joint intersection is nonempty. Keeping the six remaining bits suffices. Apply the same set, clear or flip operation to the retained bits and use the archived common host. This proves attainment even with restorations.

| Required observation | States | Bits |
|---|---:|---:|
| Some optimal host | 64 | 6 |
| First optimal host | 256 | 8 |
| Optimal price | 512 | 9 |
| Multiplicity | 512 | 9 |
| Ordered executable request | 512 | 9 |

The same counts and ignored bits hold independently at product prices 1, 2, 4 and 8 with additions priced at one. This does not certify one shared host across prices. For the first optimum only weight 16 is forgotten. At unit price the six-bit decoder used 0.23 milliseconds over the Gray sequence including the edit index. Direct lookup remains faster with the raw mask supplied. For execution the omitted request bits must be available somewhere. The value and multiplicity results on their own already recover all nine bits under future edits.


## Fifteen-slot matrix windows

[XXI obstruction](campaign21.md#a-spanning-obstruction-at-twelve) · [Nested driver](twentytwo/matrix.cpp) · [Raw masks](../artifacts/campaign22/matrix.json) · [Original basis order](../test_composition22.py)

**The rank-eight and rank-nine counts are different populations.** Each counts a host and an ordered slot mask. An exclusion rules out a binary fourteen-product replacement of this window. A pass is inconclusive.

### Rank eight

Rotate a rank-eight cut to leg zero. If a cover exists, its factors on leg one span the active space. Project out a candidate on that leg, dropping the budget to thirteen. In the result demand a spanning set on leg two with the analogous property at twelve. If the remaining cut has rank eight and contains no internal product, apply the XXI test. For each tested factor side the directions surviving the budget-eleven test must span. Projecting on that side preserves the eight-dimensional cut because the kernel would otherwise supply an internal product.

An inexpensive necessary part of the last test is that rank at most two must span at least four dimensions after that last projection. In a minimal independent cover of length $l\in[8,11]$ there are at most $2^{l-8}-1$ nonzero quotient labels. Zero labels and differences within equal-label classes are independent after choosing one base per class, giving at least $l-(2^{l-8}-1)\ge4$ such vectors. An entering matrix of rank two must come from rank three with the direction in its column space, or the transposed version. Index these planes once.

* On **all 2,557** windows, first the 1,593 without a previous forced pair, try up to sixteen full inner cut tests per window, then use the necessary part above. The two outer spanning searches continue. Across 189,872 ordered pairs, 46,375 reach the no-product test, 26,858 fail the full version and 18 fail the inexpensive version. No whole window is excluded at this stage. Drop the last product and split a remaining term to plant a fourteen-term cover on every input. Also check 35,798 direct projections of two distinct planted terms.
* [Automatic pass certificate](../artifacts/campaign22/automatic.json). Temporarily **reject every no-product rank-eight branch**, including potentially good ones. On 2,110 windows the two outer searches still find spanning sets. Thus even unlimited use of this particular inner test cannot exclude them. Failure of this deliberately strengthened search proves nothing. It localizes the open work to 447 windows. This check visits 23,278,903 ordered pairs.
* [Uncapped replay](../artifacts/campaign22/uncapped.json). An initial attempt to apply the full extension indiscriminately proved expensive. After the preceding census select the lowest no-product visit count, then lowest mask, per host from the 447. The 13 runs visit 335,264 pairs and test 34,263,469 indexed directions. **All thirteen windows fail**. These exclusions use the full necessary test, with the inexpensive filter first. The selection is targeted and gives no prevalence estimate.
* [Transfer](../artifacts/campaign22/isomorphisms.json). For each leg form the row space of its $9\times15$ matrix of factors. Seek one common slot permutation and a permutation of the three legs identifying the three labelled row spaces. Their orthogonal kernels then coincide, so taking corresponding columns to each other defines an isomorphism of their spans. Extend to ambient bases. This preserves rank in both directions. A weight profile alone is used only for indexing. Verify the entire row codes under the saved permutation. This adds ten distinct exclusions including seven Laderman masks.
* [Remaining Laderman masks](../artifacts/campaign22/laderman.json). All eight fail directly without the cutoff, closing the entire 16-window Laderman remainder in this stratum.

The new count is **31 exclusions, 2,526 undecided**. Of the latter 416 remain exposed to the unlimited inner search. They received the bounded nested search. The other 2,110 require a stronger obstruction. For each of the 21 direct uncapped exclusions, a separate test removes the final term and verifies that the resulting fourteen-term cover passes with the same unlimited settings. Never count failures of the automatic pass test as exclusions.

For the bounded archive read mask, exclusion bit, cyclic rotation offset, pairs tried, no-product tests, inexpensive and full rejects, indexed calls, first retained direction pair, planted pair trials and direct control count. The other versions stop after the retained pair. A zero pair means none retained. Apply the offset before using the pair. For a direction $u$ the projection adds $u$ to each input with a one in the least set bit of $u$. The scripts keep the host and mask for deterministic reruns, including cases where exclusion uses a whole failing span.

### Rank nine

[Sampling and path instrumentation](twentytwo/nine.py) · [Pair decisions](../artifacts/campaign22/nine.json) · [Third projection](twentytwo/deeper.cpp) · [Cut results](../artifacts/campaign22/deeper.json)

Resume the 5,936,150 unresolved XX cases. Preserve the XX shuffle, require exact agreement on earlier prefixes and counts, and take up to 64 additional masks after 128 per host and sorted rank triple. Exclude old failures from the rerun. Keep the two projections as leg and direction addresses. Only distinct ordered slice tensors count against the enlarged limit of 256.

| Population | Screened | Excluded | Screened and undecided |
|---|---:|---:|---:|
| Previous sampled survivors | 5,262 | 0 | 5,262 |
| Fresh stratified | 3,480 | 1,317 | 2,163 |

The fresh reason counts are 1,272 at code 2, 33 at 6 and 12 at 8, using the [XX decision code](twenty/projection.h). The older survivors already exhaust their distinct forced pairs. For those survivors take every third forced projection after a pair with a rank-nine cut still present, merging identical ordered tensors. Test every surviving rank-nine cut at budget eleven. There are 45,477 unique pairs summed over windows, 26,256 third projections after deduplication and 1,252 such cuts. The planted stream contributes 2,278 cuts. Neither produces a further failure. A passing test is a necessary-condition result.

Of the original denominator 5,927,408 receive no XXII reevaluation. This includes any earlier work outside these two samples. The new unresolved denominator is **5,934,833**. There is no extrapolation from the fresh sample.

### Direct completions and frozen steering

[Ordered replay](twentytwo/steering.py) · [Scores and all missed improvements](../artifacts/campaign22/steering.json)

Apply the saved projections directly to the fifteen terms. Drop zero terms and repeatedly merge terms sharing two equal factors over the binary field. Verify the nine labelled slices before and after every completed reduction. Among 2,557 retained pair addresses in the bounded rank-eight pass, 1,077 have an immediate cover of at most twelve terms. On rank nine the corresponding count is 2,616. At three projections 518 have at most eleven. No exclusion path admits such a cover by this construction. The pair addresses are local tests and may differ between branches. Their covers cannot be assumed to glue back to a fourteen-term cover. The archive supplies explicit examples in all three categories.

Use the [frozen score](twentytwo/protocol.md) on the fresh rank-nine sample. Sum squared normalized signed inner products over the 105 pairs per leg. Prefer a higher score. Compare only within a host, conditioning on the three total numbers of nonzero entries. The objective here is to find an actual exclusion. On compiler hosts retain output zero and replace output one by a four-product dot. Take two fixed addresses in each of the first five repeated left/right incidence classes of the ordered library. Prefer more shared terms, then sum the best squared normalized alignments of needed nonunit forms to retained inputs. Rebuild all 410 signed programs and compare exact additions plus products. Ties in a prediction use the first address.

| Held-out sample | Comparison | Groups | Wrong first picks | Total regret | Better candidates missed |
|---|---|---:|---:|---:|---:|
| Last five matrix hosts | Equal incidence | 211 | 56 | 56 | 58 |
| Same | Across incidences | 5 | 3 | 3 | 282 |
| Last fourteen compiler hosts | Equal incidence | 70 | 0 | 0 | 0 |
| Same | Across incidences | 14 | 14 | 28 | 30 |

Taking the first archived choice gives regrets 72, 3, 2 and 0 respectively. In the earlier host groups the score gives regrets 103, 2, 0 and 54. It is unsafe to prune on this score. The [cost ledger](../artifacts/campaign22/steering-seconds.json) separates library construction, mask scoring, dot scoring, projection replay and direct compilation. Each error records the selected index and **all** strictly better alternatives in that group.

## Execution and forward polynomial windows

[Schedules](twentytwo/execution.py) · [Per-batch choices](../artifacts/campaign22/execution.json) · [Prime checks](../artifacts/campaign22/primes.json)

On twelve 24-batch streams 22001–22012, periods six and nine cost 462,140 and 454,268 nodes. Nine wins on each stream. Both charge 71,424 for training. Probes cost 12,138 versus 8,490 and accepted execution costs 378,578 versus 374,354. Aggregate delays from the change to the next probe are 30 versus 42 batches. The earlier frozen, one-probe and rolling controls cost 629,857, 476,320 and 513,548. Delays are observed probe lags, not a guarantee of change detection.

Freeze the prior union selection at 1072 for $x^4+x+c$ and $x^5-x+c$. Each list has 16 constants and 32 inputs. Trial division and segmented sieving agree on every selected index. The budget of values tested is equal. Actual division counts differ and are in the archive. The oracle uses the individual best constants after seeing the window.

| Degree | Start | Frozen | Singles | Pairs | Union | Spectral | Oracle |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1104 | 88 | 85 | 88 | 95 | 21 | 114 |
| 4 | 1136 | 86 | 86 | 80 | 84 | 15 | 104 |
| 5 | 1104 | 83 | 77 | 79 | 79 | 35 | 115 |
| 5 | 1136 | 77 | 78 | 77 | 78 | 49 | 110 |

The union wins at equal list size with 336 hits versus 334 frozen, 326 singles and 324 pairs. This ranking changes at equal division work. A [second implementation](twentytwo/equal_work.cpp) reproduced all twenty full counts of divisions and hits. In each window give the four main methods the smallest full division count among them. Visit candidates by increasing input then by the stored constant order. Spend the tail of the budget on the next candidate, counting only completed primality decisions. The spectral control exhausts its list early.

| Window | Division budget | Frozen | Singles | Pairs | Union |
|---|---:|---:|---:|---:|---:|
| 4 / 1104 | 9,547,576 | 86 | 85 | 88 | 88 |
| 4 / 1136 | 9,595,020 | 79 | 80 | 80 | 79 |
| 5 / 1104 | 215,630,521 | 79 | 77 | 77 | 77 |
| 5 / 1136 | 233,462,348 | 76 | 76 | 77 | 76 |
| **Total** | | **320** | **318** | **322** | **320** |

The [ledger](../artifacts/campaign22/equal_work.json) records hits, completed candidates and divisions spent inside the still-unresolved candidate. This is a retrospective budget match. The [screen and selection costs](../artifacts/campaign22/primes-seconds.json) remain separate.
