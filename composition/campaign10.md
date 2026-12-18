# Gadget composition X · Which intermediate choices are forced?

**18 December 2026** · [Scope from IX](campaign9.md#6-next-experiments) · [Digit complexes and Work2](campaign10_digits.md) · [Evidence](../artifacts/campaign10) · [Runner](campaign10.py) · [Checks](../test_composition10.py)

The compiler now gets the Oh–Kim–Moon edit right. The decisive change is to allow an expression that takes one extra term before sharing. On Smirnov walk 2 the same rule finds an intermediate outside the signed subform library, saving an addition there too. Separately, a forced pair in the quotient and a projection argument let us finish the entire matrix census.

| Line | Outcome | Scope |
|---|---|---|
| Compiler | **72 additions** on Smirnov walk 2, down from 75 in IX and 73 in the signed library | Fixed 23 products, three separate linear stages |
| Lifting | **Rank two** is optimal for a transported witness on five three-presentation and two nine-presentation components | Flat linear transport fixing overlaps, including seven controlled targets in the wider edge study |
| Matrix rank | **No 12-to-11 replacement in 17,577,014 windows** | Thirteen hosts for $3\times3$ multiplication over $\mathbb F_2$ |
| Walsh | **55 excluded** on all 110,592 fixed-cost replacements | One internal clade changed, one or two centres, natural order, half-scale output |
| Execution | The 12-example planner recovered its cost against printed order within one four-batch replay | Four unseen batches, all rejections. Fresh polynomial prime hits counted separately |
| [Digits](campaign10_digits.md) | Of **360 independent cycles**, 146 independent combinations give zero signed carry totals. Seven such directions survive the full marked gluing at 294001 | Ten based complexes of prime returns, six radices and one explicit choice of Work2 identifications |

## 1. Choosing expressions and purchases together

### From the two output stages to all thirteen hosts

[IX](campaign9.md#3-choosing-the-forest-with-its-consumers-in-view) preferred the original Oh–Kim–Moon scheme by one addition. The earlier finite signed library preferred the edit by one. The two output stages were a useful starting point. Reconnecting existing wires brings the edited output from 32 to 31, tying the original. The remaining decision lies in the **left input**. Both left inputs cost 23 after rewiring. The edited one reaches 22 by exposing $x_1+x_4$, used by gates 29, 30 and 31. This gives totals $(23,17,31)$ and $(22,17,31)$.

[The new compiler](ten/compiler.py) takes the selected one-layer IX forest per stage. Signs and fan-out are free. Inputs are numbered 1 through 9. For a required signed form, assign states $-1,0,1$ to the internal vertices of each component, starting with parent state zero. A change of state contributes that many signed copies of the subtree sum. Leaves supply the remaining coefficients. Every alternative is recomposed and checked over the integers. Cost here is the number of terms in that expression before assembling or reusing them.

The three nested experiments use the same search limit of 200,000 visited states per stage per alphabet.

1. **Rewire** starts with all integer wire forms of the IX circuit, including inputs and outputs, modulo overall sign. A previously requested output may feed another gate.
2. **Ties** adds all nonzero ternary pair sums from every minimum-length residual expression on that forest.
3. **Joint** also admits pairs exposed by expressions one term longer. Additions may cancel a coefficient, so a useful pair can lie outside every signed subform of a demand.

Within each alphabet, enumerate every two-parent signed rule with a result in the alphabet. [The finite solver](six/overlap.py) searches sets of selected forms, starting from the required outputs and inputs. It closes the set under executable rules, branches on missing parents and uses disjoint families of required purchases for a lower bound. If only cyclic dependencies remain, some first missing gate must use no missing parents. Trying those rules also covers cycles. An executable set gives a circuit. IX supplies a feasible upper bound in every alphabet. At most 166 states were visited in any search. Thus each reported minimum is exact for its alphabet. The forest generates candidates without requiring their purchase.

Across 39 stages there were 844 distinct demands counted per stage, 888 minimum assignments and 1,346 assignments one term longer. The largest joint alphabet contained 103 forms. The compiler checks the forward and transposed maps and replays all 81 ordered matrix-unit pairs for each selected program. The output stage is charged after transposition.

| Host | IX | Rewire | Ties | Joint | VI library |
|---|---:|---:|---:|---:|---:|
| Oh–Kim–Moon | 72 | 71 | 71 | 71 | 71 |
| Its edit | 73 | 71 | 71 | **70** | 70 |
| Courtois–Bard–Hulme | 78 | 73 | 73 | 73 | 73 |
| Its edit | 76 | 72 | 71 | 71 | 71 |
| Laderman | 62 | 62 | 62 | 62 | 62 |
| Smirnov | 68 | 66 | 66 | 66 | 66 |
| Its edit | 68 | 66 | 66 | 66 | 66 |
| Smirnov walk 0 | 75 | 71 | 71 | 71 | 71 |
| Walk 1 | 74 | 70 | 70 | 70 | 70 |
| Walk 2 | 75 | 73 | 73 | **72** | 73 |
| Walk 3 | 77 | 73 | 73 | 73 | 73 |
| Walk 4 | 74 | 70 | 69 | 69 | 69 |
| Walk 5 | 74 | 72 | 71 | 71 | 71 |
| **Sum** | **946** | **910** | **907** | **905** | **906** |

On walk 2 the left stage admits $x_3+x_9$ and $x_1-x_4-x_5$. The latter, wire 25, is outside the VI library. Gate 28 subtracts it from wire 26, cancelling $x_1$. Gate 31 subtracts wire 24 from it, cancelling $x_5$. The resulting forms are $x_4+x_5+x_7+x_8$ and $x_1-x_3-x_4+x_6$. The [saved programs](../artifacts/campaign10/compiler.json) include the rules actually used and the new forms. Laderman stays at its [62-addition floor](campaign7.md#3-a-floor-of-62-additions).

## 2. A criterion for three overlaps and a test on larger fibres

Use [IX's correction equation](campaign9.md#2-how-simple-can-a-transported-obstruction-be) at a normalized lift modulo four. On a presentation $i$ write $A_i=\ker J_i^\top$ and $\lambda_i(p)=p^\top b_i$. A binary covector reading one in $A_i$ certifies failure of that lift to advance a digit. Each edge must preserve the reading and fix the entire intersection pointwise. Flatness requires identity around every loop. A section is one consistent choice of witness at every vertex.

### The balanced case

Suppose the three readings agree on each pair intersection, the common intersection is $H$ of dimension $h$, each pair has dimension $h+d$ and each $A_i$ has dimension $h+2d$, with $d>0$. Flat frames on the triangle exist exactly in the following cases.

* If the reading is nonzero on $H$, frames always exist.
* Otherwise let $m$ count the pair intersections with nonzero reading. Frames exist for $m=0,2$, and for $m=3$ provided $d\ge2$.

Indeed, identify the three spaces with the same coordinate space using flat transport. Modulo $H$, any two pair intersections are complementary. Take two as the axes. The third projects isomorphically to each axis and can be made the diagonal by choosing bases. When the reading vanishes on $H$, the three restrictions therefore have the form $u,v,u+v$ in those bases. Over $\mathbb F_2$ exactly one nonzero entry is impossible, and three require two distinct nonzero functionals. Conversely choose such functionals and align the three block bases with them. Use the [axis and diagonal frames](campaign9.md#2-how-simple-can-a-transported-obstruction-be) to identify the overlaps. If $H$ already reads one somewhere, use that vector to clear the reading of every other block vector. This proves sufficiency too.

### Edge feasibility

Keep trials 2275 and 6213 unchanged. To vary the geometry in a controlled way, use the earlier [seed-55 generator](six/contact.py) and the additional trial indices below. For each new binary tensor, evaluate the first minimum recipe in integer representatives, then add $4b$ to that target. Take the first coordinate mask $b$ by weight one through three and lexicographic support that vanishes on the common intersection and reads nontrivially on every $A_i$. This deliberately constructs obstructions in the selected component. It does not estimate their frequency. The [runner](ten/transport.py) checks the actual residual on every vertex of the largest shear component. Trials 2 and 9 each have sixteen additional isolated vertices outside that component.

For a pair of labels, a linear edge is feasible here if the dimensions agree. Both readings are nonzero and agree on the overlap, so a basis there extends using aligned readings. Separately enumerate all term permutations and triples of invertible binary factor maps carrying one five-term presentation to the other. The full factor spans determine a map once the term permutation is fixed. With primal action $G$ on tensors, test $G b_i+b_j\in\operatorname{im}J_j$ for reading compatibility, then $G^\top p=p$ on the intersection for pointwise fixation by the dual action $G^{-\top}$. The three product counts below are totals over unordered adjacent **label pairs**, with each pair tested in one direction.

| Trial | Offset mask | Labels | Vertices / edges | Linear failures among mixed label pairs | Product maps / reading / fixed | Fundamental loops checked |
|---|---:|---:|---:|---:|---:|---:|
| 2275 | original | 3 | 12 / 36 | 0 of 3 | 0 / 0 / 0 | 25 |
| 6213 | original | 3 | 12 / 36 | 0 of 3 | 2 / 1 / 0 | 25 |
| 4 | 1 | 3 | 12 / 36 | 0 of 3 | 0 / 0 / 0 | 25 |
| 12 | 5 | 3 | 12 / 36 | 0 of 3 | 0 / 0 / 0 | 25 |
| 17 | 2,147,483,648 | 3 | 12 / 36 | 0 of 3 | 0 / 0 / 0 | 25 |
| 2 | 4 | 8 | 80 / 288 | 8 of 12 | 0 / 0 / 0 | — |
| 9 | 32 | 8 | 80 / 288 | 8 of 12 | 4 / 0 / 0 | — |
| 107 | 256 | 9 | 144 / 864 | 0 of 18 | 8 / 0 / 0 | 721 |
| 364 | 128 | 9 | 144 / 864 | 0 of 18 | 8 / 0 / 0 | 721 |

The eight-label cases have adjacent spaces of dimensions 17 and 18, ruling out 128 edges in each. We stop there. All five triangles have $(h,d)=(10,3)$ with two nonzero pair readings. The nine-label cases have dimension 18 and common intersection dimension six.

### Proving the minimum witness rank

Form the direct sum of the $A_i$ and identify every vector appearing on both sides of an edge. A flat system is equivalent to maps into a common coordinate space that are invertible on every summand and agree on the identified vectors, with a common reading. The quotient surjects onto the ambient sum. In each of the seven feasible cases these dimensions agree, 19 for the triangles and 24 for the nine-label examples. Thus every such coordinate map factors through the actual ambient sum.

For each proposed section $p_i$, the map must kill the span of $p_i+p_0$. This span must meet every $A_j$ trivially. The condition also prunes partial assignments. Exhaust all reading-one product covectors, respecting forced equalities on overlaps. **No rank-one assignment passes these necessary tests.** Then allow sums of two products by matching derivative signatures as in IX. Choose coordinate rows annihilating the differences, starting with a common extension of the readings and insisting on independence on every summand. A seeded search supplies explicit projections, whose restrictions give the upper bound. Verify every edge on the section and every fundamental loop on a basis.

The [certificates](../artifacts/campaign10/transport.json) give maximum witness rank **exactly two** in all seven components. The existence proof is the saved linear map. A failed randomized attempt alone would provide no exclusion. No adjacent mixed pair in this study admits a presentation-induced product change passing both requirements.

## 3. Twelve products and an eleven-product budget

**A 22-product integer scheme must omit at least thirteen of the 23 terms of each tested host.** If it retained eleven identical rank-one summands, subtracting them would express the remaining twelve using at most eleven products. Reduce that equality modulo two. The census below rules it out. This also covers equivalent factor signs, reordering and coefficients admitting the reduction. It leaves unrestricted rank, different hosts and denominators divisible by two open.

### Coverage

The [thirteen hosts](eight/corrections.py) are the four originals, three edited originals and six Smirnov walks. Check all 729 ordered integer coefficients per host, independence of the companion matrices on all three cuts and distinct pair-rank histograms under the [basis actions from VIII](campaign8.md). Enumerate $\binom{23}{12}=1,352,078$ masks per host. [The first pass](../artifacts/campaign10/strata.json) counts sorted triples of cut ranks, then takes a partial shuffle with seed 1001 and at most 256 masks per host and maximum-rank stratum. Counts include windows shared between hosts.

| Host | Largest rank 7 | 8 | 9 |
|---|---:|---:|---:|
| Courtois–Bard–Hulme | 13 | 63,041 | 1,289,024 |
| Its edit | 26 | 69,483 | 1,282,569 |
| Laderman | 0 | 27,042 | 1,325,036 |
| Oh–Kim–Moon | 27 | 56,191 | 1,295,860 |
| Its edit | 36 | 52,672 | 1,299,370 |
| Smirnov | 48 | 75,613 | 1,276,417 |
| Its edit | 32 | 60,577 | 1,291,469 |
| Smirnov walk 0 | 20 | 52,130 | 1,299,928 |
| Walk 1 | 21 | 54,327 | 1,297,730 |
| Walk 2 | 16 | 46,584 | 1,305,478 |
| Walk 3 | 24 | 55,277 | 1,296,777 |
| Walk 4 | 20 | 50,664 | 1,301,394 |
| Walk 5 | 24 | 58,976 | 1,293,078 |
| **Total** | **307** | **722,577** | **16,854,130** |

Let $W$ be the space of matrix slices in a cut, $r=\dim W$, and $U$ the span of rank-one points in $W$, with $u=\dim U$. A budget $B$ suffices precisely if $W$ lies in a space $S$ of dimension at most $B$ spanned by rank-one matrices. Expressing the slices in that basis gives the missing factor vectors. One failed cut is conclusive.

**Rank nine.** The quotient has at most two dimensions. Apply the [plane test from IX](nine/windows.cpp) with budget 11. The low-rank span excludes 18,495 windows and the plane test excludes the remaining 16,835,635. [The census](../artifacts/campaign10/planes.json) counts 3,866,631,388 pairs of productive classes, 10,647,762 actual joins after dimension pruning and 3,301,257 final triple checks.

### A forced line at rank eight

Choose a rank-one basis of $U$ and extend it to a rank-one basis of $S$. This works by adjoining members of any rank-one spanning set. Put $e=\dim(S/W)$. The $r+e-u$ external basis points occupy at most $2^e-1$ nonzero classes. Whenever
$$
r+e-u>2^e-1,
$$
two points occupy the same class. Their sum lies in $W$ outside $U$ by independence. It has rank exactly two. This yields a complete list of possible **lines** by splitting every rank-two element of $W$ outside $U$ in the three possible unordered ways. A split $a+b$ supplies the extension $W+\langle a\rangle$. Adjoining either summand gives the same extension.

For $r=8,u\le3$ the inequality holds for every $e\le3$. The [line solver](ten/lines.cpp) deduplicates extensions by reduction modulo $W$ and runs the rank-nine plane test on each. In the [sample](../artifacts/campaign10/sample.json), trying every maximum cut rules out 3,323 of 3,328 rank-eight windows before projection. The three-digit histogram keys count maximum cuts, unresolved cuts, and whether a forced line argument applies on at least one cut. A lower-dimensional cut has more quotient directions and is skipped at this stage.

For the census, prefer a maximum cut with the inequality, breaking ties by fewer rank-two directions. The [counts](../artifacts/campaign10/lines.json) for $u=0,1,2,3,4$ are 35,531, 190,521, 296,135, 199,618 and 772. All 10,151,089 extensions fail. Only the 772 windows with $u=4$ need another method.

### Projecting away a necessary product

The [final solver](ten/project.cpp) uses two necessary conditions.

1. For a rank-one matrix $a\otimes b$ in $W$, a covering basis can be chosen to contain it. Quotient either companion leg by its corresponding factor. The term disappears, so the projected tensor must have rank at most ten. Test a maximum cut of the projected tensor. The same argument applies to two distinct internal points, independent over $\mathbb F_2$, with budget nine after killing both. One point already suffices for all 772 remaining rank-eight windows and 290 rank-seven windows.
2. A decomposition can be projected into the original active spaces without changing the tensor. Its factors on each leg must span that active space. For each nonzero direction $x$ on a selected leg, quotient by $\langle x\rangle$ and test budget ten. If the test fails, no term in an active eleven-product decomposition can have factor $x$. Even if some directions remain, they must span the leg. Each of the last 17 windows fails this condition after all 127 directions on a seven-dimensional leg.

For the projected tests use the exact inside, line, plane and [three-space](nine/fano.cpp) routines at zero through three extra dimensions. Any greater slack is left unresolved by that particular test. Across the two strata, 3,245 projected tests use the three-space routine. The [per-mask records](../artifacts/campaign10/matrix.json) give mask, reason (1 for a single point, 2 for a pair, 3 for insufficient span), projections tested, three-space calls and directions tried. There are **zero unresolved windows**. This avoids direct enumeration of four-dimensional quotient spaces.

## 4. A replacement experiment for Walsh circuits

Use the [charged legal graph](campaign8_walsh.md#1-what-a-change-on-the-tree-costs) of half-scale signed states for $H_{16}/2$, with free sign and permutation wiring. Replace one internal clade in the natural balanced tree. If a parent joins $(a,b)$ to $c$, replace $(a,b)$ by $(a,c)$ or $(b,c)$ and reconnect the third child. Apply this at each of fourteen non-root internal clades. This changes exactly one support and preserves the root sum. For centres 0 and 85 the second orientation can change the number of reusable signed sums. Retain the 26 of 28 rotations that keep setup at 25. For centre 0 alone all 28 keep setup at 16.

[The search](ten/walsh.py) checks all 2,048 placements per setup, modulo row translation and complement. It restores ordered outputs including sixteen doublings on 24 greedy programs per setup. All 1,296 are live. Costs below are before these final doublings.

| Centres | Placements | Needed prescribed tours | Needed cut packing | Needed reordered packing | Best greedy |
|---|---:|---:|---:|---:|---:|
| 0 | 57,344 | 21,632 | 3,866 | 140 | 65 |
| 0, 85 | 53,248 | 7,920 | 1,612 | 8 | 64 |

**All 110,592 placements cost at least 56.** This rules out the 55 and 53 targets in this family. The best existing direct construction remains 57 and the composed construction costs 56. A lower bound of 56 leaves equality possible.

First use IX's exact graph metric and the tour bound obtained by doubling a connecting tree. For difficult placements [prescribe a terminal edge](ten/tours.cpp) and reweight by vertex potentials. A doubled tree can traverse the prescribed path first, retaining internal terminals at later visits. A reweighted spanning tree off the prescribed root plus its two incident edges, one prescribed, bounds that tour below after removing the potential contributions. The [records](../artifacts/campaign10/walsh.json) store the bound in eighths and the potentials. A Python solver and an independent Kruskal replay check the prices. Eighty placements still have lower bound 53 at this stage.

### Directed cuts settle the remainder

Contract the setup centres. Choose any required vertex as root and orient a connecting tree away from it. Every region containing a terminal and excluding that root needs an **entering arc**. A family of such regions with disjoint entering arc sets therefore costs at least its cardinality. Opposite orientations of an edge may belong to different cuts since the oriented tree uses at most one.

[The packing algorithm](ten/cuts.cpp) grows a region backwards from a terminal through all previously charged incoming arcs. If it reaches the root, drop this terminal. Otherwise charge the whole entering cut once. No previously charged arc enters the closed region. Cycle through terminals and try different roots until the packing reaches $56-\text{setup}$.

[The first order](../artifacts/campaign10/cuts.json) succeeds on 5,330 placements. All 148 remaining cases succeed on the first [seeded reshuffle](../artifacts/campaign10/retry.json) in a budget of sixteen orders. A record gives the number of cuts, key $32h+r$ for shuffle index $h$ and root position $r$, and the combined lower bound. [Audit replay](../artifacts/campaign10/audit.json) rebuilds each winning family, marks region memberships by vertex and checks that every cut meets a terminal, misses the root and charges each ordered neighbour pair at most once across the entire family. This final check is independent of the growth cost counter.

## 5. Reusing an arithmetic schedule

The [frozen evaluator](ten/execution.py) exposes `frozen(env)` for the dictionary of 26 integer inputs. Its order is $(7,3,4,10,0,1,2,5,6,8,9,11,12,13)$, zero-based. The shared computation graph is cached. Each replay has a fresh value table. The order was fixed by IX before the new batches.

Train on the first 1, 4, 16 or 64 tuples of **each** IX training batch, with IX's measured prices. The new greedy planner tracks only the current prefix, its surviving inputs and the nodes already paid for. At each step maximize rejections per fresh charge, breaking ties by index. The earlier subset implementation agrees on all four orders. All 192 examples recover the frozen artifact. Exclude the 2,208 previous tuples and evaluate 64 new inputs at each width 256, 512, 2,048 and 4,096 using seeds 1001–1004. The largest observed operand is 114,697 bits, within calibration. All 256 tuples are rejections. Instrumented evaluation, direct constraints and ordinary replay agree.

| Order | Nodes | Planning ms | Replay ms | Four-batch replays to recover planning versus printed |
|---|---:|---:|---:|---:|
| Printed | 11,488 | 0 | 53.77 | — |
| Frozen IX | 5,468 | 0 | 9.50 | 1 |
| Train 3 | 7,237 | 6.21 | 13.73 | 1 |
| Train 12 | 5,006 | 35.11 | 9.59 | 1 |
| Train 48 | 4,808 | 135.91 | 9.22 | 4 |
| Train 192 | 5,468 | 538.69 | 9.50 | 13 |

[Planning](../artifacts/campaign10/execution-seconds.json) includes profiling, pricing and order selection. Report the median of nine plans and the sum of four medians of fifteen replays, with shuffled orders after warmup. Identical schedules share timings. The graph and calibration are shared inputs. Divide planning time by the positive replay saving and round up, with one replay minimum. These are estimated break-even counts under the measured workload. Against the frozen order only the 48-example plan shows a positive saving, about 0.28 ms, implying 485 replays. That difference is small on a shared machine. Use the existing order by default. [The deterministic counts](../artifacts/campaign10/execution.json) provide a more stable comparison of work.

### Independent prime-yield control

Continue the [polynomial controls](nine/primes.py) on fresh 32-value intervals, freezing the IX union shortlist from start 304 for each degree. Use the same small-prime masks through 31 and sixteen odd constants from 1 through 511 per method, with $\gcd(c,15)=1$ for the quintic. Trial divide every selected value from the first prime and verify each result with an independent interval sieve.

| Polynomial, start | Frozen | Single | Pair | Union | Spectral |
|---|---:|---:|---:|---:|---:|
| $x^4+x+c$, 336 | 85 | 96 | 84 | 86 | 20 |
| $x^4+x+c$, 368 | 109 | 111 | 96 | 113 | 23 |
| $x^5-x+c$, 336 | 99 | 99 | 98 | 98 | 49 |
| $x^5-x+c$, 368 | 91 | 91 | 89 | 89 | 54 |
| Verified hits | 384 | **397** | 367 | 386 | 146 |
| Trial divisions | 44,651,345 | 45,062,959 | 44,412,560 | 44,715,198 | 23,445,740 |

[Single leads this time](../artifacts/campaign10/primes.json), reversing the small union advantage in IX. The spectral score again selects many quickly rejected values. The separate [digit study](campaign10_digits.md) keeps the isolation ranking experiment closed.

## 6. Next experiments

1. **Compiler.** Start with the cancelling wire on Smirnov walk 2. Add the joint candidates to the full signed alphabet and test the union on all stages. For each winning wire measure the cost of forbidding it. Try selecting product edits by the cost after this optimization.
2. **Lifting.** Use the quotient by edge identifications as the underlying coordinate space. Find examples where its dimension exceeds the ambient sum and check whether the extra degrees of freedom lower witness rank. For unequal dimensions test explicit maps on invariant subspaces, recording the information lost.
3. **Matrix rank.** For thirteen products and budget twelve, rank-nine cuts with $u\le4$ again force a pair. Count the work on a stratified sample first. Test projection on the other cuts, especially the cases where no internal product is available. Cache equal projected tensors across walks.
4. **Walsh.** Use the directed cut certificates to screen joint changes to the setup and the paths. Test two simultaneous replacements and circuits that share intermediate sums across the two eight-point transforms. Keep a live 55 as the first target.
5. **Execution.** Use the frozen evaluator as a baseline on shifted input mixtures. Compare small training samples over repeated splits and price adaptation against actual savings over the frozen order. Keep the two simple polynomial screens as yield controls.
6. **Digit geometry.** Localize the factor four at 3085553 by deleting bases and routes. Test whether it remains after changing the generating increments. On the Work2 side compare several markings, including ones selected by integer endpoints before computing carries. Keep prediction closed under [IX's stop rule](campaign9_digits_results.md).

## 7. Reproduction

Run at repository root with Python 3.11 or later and `g++` supporting C++17 and unsigned 128-bit integers. [The runner](campaign10.py) builds in temporary directories. The matrix panels use four host workers. The prior circuits, labels and IX arithmetic calibration are pinned to this repository. By default each panel reads its Campaign X prerequisites from [the archive](../artifacts/campaign10). The following commands regenerate them in dependency order.

~~~sh
out=$(mktemp -d)
for panel in compiler transport strata planes sample lines matrix walsh cuts retry audit execution primes digits
do
    python -B -m composition.campaign10 "$panel" --inputs "$out" \
        --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    diff -q "artifacts/campaign10/$panel.json" "$out/$panel.json" || exit 1
done
python -B -m unittest -v test_composition10 test_composition9 test_digit_pilot \
    test_composition8 test_composition7 test_parsimony test_composition6
~~~

The timing files vary with the machine. To replay only the final directed cut certificates, run `python -B -m composition.campaign10 audit`. To check the original Work2 inputs as well as the compact reconstruction, set `COMPOSITION_WORK2` to the continuation's evidence directory when running `digits`. Both modes gave the same digit record.

The [tests](../test_composition10.py) include known feasible rank covers, comparisons with VIII's three-space search in original coordinates, circuit replay, an independent spanning-tree implementation for all 29,552 prescribed tours, reconstruction of the section coordinates and modular checks of the carry lattice. Full enumeration, cut replay and the regression suite are separate operations.
