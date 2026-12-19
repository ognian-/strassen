# Campaign XV · Shared products and the cost of keeping records

19 December 2026 · [Campaign XIV](campaign14.md) · [Mathematical results](campaign15_math.md) · [Driver](campaign15.py) · [Evidence](../artifacts/campaign15) · [Tests](../test_composition15.py)

**The hybrid compiler saves products on partial outputs, and the new binary test excludes 93,165 more substitution windows.** In the direction problem we obtain exact record-preserving costs at every two-copy allowance and at allowance one for arbitrary powers. For five-mode Fox H measurements a certified collision resolves the extra-scalar question over the nonnegative reals.

| Line | Outcome |
|---|---|
| A · Compiler | All 1,603 neighbors admit the support inclusion. 59 executable hybrid plans appear on the lower envelope |
| B · Transport | 1,488 checked binary frames and four quotient collapses in the original lift family, with no undecided section classes |
| C · Matrix rank | 10,344,575 of 10,623,470 fourteen-slot windows excluded, leaving 278,895 open |
| D · Walsh | 56 remains sharp with two new forms, including dependent recipes |
| E · Execution | A fitted schedule with at most five batches between probes uses 425,326 nodes on fresh streams. Two forward yield windows checked |
| [F · Digits](campaign15_math.md#f-new-observation-bases) | Each fresh chart absorbs both old modulus-sixteen witnesses. Base 55 needs a pair of rows |
| [G · Directions and RDIC](campaign15_math.md) | Unequal record costs, six explicit schedules, and certified row combinations covering 4,555 of 4,699 fresh failures |
| [H · Fox H](campaign15_math.md#h-a-positive-real-collision-on-five-modes) | Two observation orders fail on positive real products. One explicit scalar from the next order suffices |
| [I · Inclusion–exclusion](campaign15_math.md#i-sharing-restricted-union-corrections) | 591 shared decisions and 201 terminal values encode 61,440 restricted corrections |

## A. A hybrid partial-output compiler

[Search](../artifacts/campaign15/search.json) · [Costs and bases](../artifacts/campaign15/compiler.json) · [Programs](../artifacts/campaign15/hybrid.json) · [Evaluator](fifteen/hybrid.py)

### The next neighborhood

From all 41 minima in XIV, take every signed edit path of length at most two and deduplicate ordered hosts. Solve 2,214 stage problems with the fixed IX forest. Verify the 1,603 assembled circuits against all ordered matrix-unit pairs. The counts at 66, 67, 68, 69 and 70 additions are 41, 138, 383, 585 and 456. This step adds no new 66 and finds no 65.

The hosts have 61 ordered output-support lists. For each, construct a bipartite graph joining a reference slot of XIII host 111 to every slot whose output support contains it. Augmenting paths find a perfect matching for all lists. Checking the 511 nonempty masks independently confirms no neighbor uses fewer live products. This extends XIV's product conclusion. The [stagewise addition comparison](campaign14.md#a-support-inclusion-and-a-finite-price-certificate) still concerns the 41 minima.

### Direct entries can use work we have already paid for

Keep a nonempty core of output entries from one of the 41 rebuilt programs. Slice and resynthesize the core as in XIV. For each remaining requested entry compute the length-three dot in a possibly different basis,
$$
 a^\top b=\sum_{i=1}^3(a^\top u_i)(v_i^\top b),\qquad \sum_i u_iv_i^\top=I_3.
$$
Enumerate unordered ternary bases with unimodular determinant and ternary inverse, identifying signs on each matched pair. There are 97. Use the signed linear forms at the products of the core. A dot may use any of these for free, including three-letter forms. Permit new input preparations with two nonzero letters at one addition each. Charge the union of those preparations across all dots. Allow unit letters for free. Each dot requires two output additions. Products with both factors matching a live core slot up to sign are reused. Products from two distinct dot positions cannot coincide, since their row or column supports are disjoint on one side.

For each dot retain the maximum product saving for each set of preparations. Discard a choice if another uses a subset and saves at least as many products. These comparisons persist after taking unions with any later requirements. Combine successive dots by set union and addition of savings. A core using $P$ products and $A$ additions, with $k$ new dots, $h$ reused products and $t$ distinct new preparations, costs
$$
 (P+3k-h)c+A+2k+t
$$
at product price $c\ge0$. Compare the lower envelope against direct evaluation and the pure core. This model fixes the core before growing dots and charges the declared inputs. It does not expose arbitrary intermediate wires or jointly resynthesize the enlarged program.

The [enumerator](fifteen/compiler.py) prices 2,709,876 retained plans, including 2,013,226 with shared products. The archive stores positive-length price intervals as `[products, additions, lower, upper, host, core, dot choices, reused]` with rational endpoints. A null upper endpoint denotes infinity. At an endpoint either adjacent plan works. Host $-1$ is direct evaluation. Every shared plan on this envelope is emitted as a signed arithmetic circuit. The evaluator reads 18 row-major inputs and returns the requested entries in increasing bit order.

| Product price | XIV total | Hybrid total | Strictly cheaper requests |
|---:|---:|---:|---:|
| 1 | 11,520 | 11,520 | 0 |
| 12 | 87,552 | 87,552 | 0 |
| 16 | 115,171 | 115,165 | 1 |
| 24 | 170,291 | 170,149 | 39 |
| 32 | 225,331 | 224,847 | 52 |
| 64 | 445,066 | 443,471 | 54 |
| 128 | 884,298 | 880,719 | 54 |

Minimizing the product count alone saves one product on 31 of the 511 requests compared with the cheaper of direct evaluation and XIV. The other 480 counts are unchanged. Some of those requests still benefit from fewer additions.

**Example.** Request mask 503 omits just bit 3. Host index 1 supplies mask 375. For bit 7 use basis 57, with row $a$ and column $b$ indexed from one,
$$
 a_2(-b_1+b_2-b_3)+(a_2+a_3)b_3+(a_1+a_2)b_1 .
$$
One product is already available. The final price is $21c+53$, versus $21c+59$ for rebuilt host 111 and $24c+16$ directly. The hybrid takes over at $c=37/3$. All 59 shared circuits pass the 81 matrix-unit checks, including sign changes, with additional signed integer tests in the suite.

## B. Searching the original lifts for a field obstruction

[Induced graph survey](fifteen/transport.py) · [Section classes and replay seeds](../artifacts/campaign15/transport.json)

XIV constructed an [injective quotient with no binary frame](campaign14.md#an-injective-quotient-without-compatible-frames). Return to all nine original lift instances from X. Take every connected induced subgraph with equal fibre dimensions and at least one cycle, including leaves. For the two unequal instances this retains only equal-dimensional vertex subsets. Recompute the rank-one options with reading one on the actual fibres. Enumerate sections up to the [incident-span reduction](thirteen/transport.py). A reading-preserving basis change fixing all incident overlaps can take any outside option to any other outside option.

| Cases | Graphs | Graphs with local sections | Section classes | Frames | Collapses |
|---|---:|---:|---:|---:|---:|
| 2275, 6213, 4, 12, 17 | 5 | 0 | 0 | 0 | 0 |
| 2, 9 | 2 | 2 | 10 | 10 | 0 |
| 107 | 262 | 108 | 687 | 687 | 0 |
| 364 | 262 | 113 | 795 | 791 | 4 |

For a fixed section identify the witnesses and all required overlaps in the direct sum. Test each fibre for injectivity into the resulting quotient. For every injective case a common projection was found. Invert it separately on each fibre and verify ranks, reading, section and every overlap map. The archive records the option indices and either zero for a collapse or the seed of the successful construction. A failed projection search would be recorded as undecided. There were none. The conclusion is specific to these induced subgraphs and readings.

## C. Charging actual rank-one points

[Filter](fifteen/matrix.cpp) · [Join to XIV](fifteen/matrix.py) · [New exclusions by host](../artifacts/campaign15/matrix.json)

Start with the 349,042 rank-nine masks left by [XIV](campaign14.md#c-joint-quotient-classes-in-fourteen-slots). Retain the same spanning test for each active leg on each rank-nine cut. A proposed thirteen-product cover, after killing a direction used by one product, must leave a cover by at most twelve products. A rank drop is allowed. Otherwise the projected slice space $W$ has dimension nine. A shorter independent cover can be extended to twelve independent products. Its labels modulo $W$ then span a binary three-space.

### Exact test inside a fixed three-space

Write $I$ for the span of the internal rank-one products. A nonzero label is productive if two products with this label differ by a vector outside $I$. Catalogue every such difference through the three decompositions of the associated rank-two point. For a proposed three-space $L$, let $D$ be the sum of $I$ and the differences attached to all productive labels in $L$. XIV required $\dim D\ge5$. That is necessary because at most seven nonzero labels can occur among twelve independent products.

Suppose three independent productive labels $a,b,c$ span $L$. Choose actual catalogued representatives $x,y,z$. For the four remaining labels take the candidate representatives
$$
 x+y,\quad x+z,\quad y+z,\quad x+y+z.
$$
For each such $m$ enumerate the 512 shifts $w\in W$ until $m+w$ is rank one. If it exists add that $w$ to $D$. Any two successes differ by a vector already in the original $D$, including when the label is unproductive. Thus one success per label suffices.

The span of **all actual products** above $L$ now has dimension three plus the augmented rank of $D$. Indeed the first three representatives supply independent quotient coordinates. Subtracting their sums from the other products gives exactly the added shifts modulo differences. Every difference is itself in the product span. Therefore the allowance of twelve is attained on this plane precisely when the final rank reaches nine. Selecting a basis then gives twelve distinct products. This deals with the possible dependence between labelled representatives, even when each individual class has enough differences.

For efficiency enumerate only the lexicographically first productive basis of a plane. If a smaller productive point could replace a basis point appearing in its expression, skip that basis. Four remaining labels can increase rank by at most four, giving an early exit. The survey conservatively passes projected directions with internal rank at least three, catalogues above 21 productive labels after earlier filters, and cases where rank five is already possible on a line or one label. The latter may have completions using new singleton labels outside the line. All other productive supports that could pass must contain an independent triple.

### Population and controls

The search visited 66,464,556 directions and built 44,411,927 catalogues. It passed 4,476,348 on the catalogue cap and 1,434,676 on the short-span allowance. It inspected 411,264,884 candidate planes reaching the difference threshold and began 416,632,299 shift searches. In the final test 735 projected directions found a plane and 7,794,938 failed. Directions, planes and original masks have different denominators. A positive projected test alone cannot give a complete substitution.

| Stage | Newly excluded | Rank nine open | Rank eight open | Total open |
|---|---:|---:|---:|---:|
| Through XIV | — | 349,042 | 23,018 | 372,060 |
| Through XV | 93,165 | 255,877 | 23,018 | **278,895** |

The cumulative total is **10,344,575 of 10,623,470** on the thirteen binary hosts. Rank eight is unchanged. The independent test groups every nonzero rank-one matrix in five-by-five and seven-by-seven binary spaces by quotient label and ranks all products over candidate planes. It uses random spaces, spaces planted inside twelve independent products and perturbations that replace a singleton representative while preserving the five productive labels. The test checks that both positive and negative cases reach the new filter.

## D. Two new Walsh forms

[Two-gate enumeration](fifteen/walsh.cpp) · [Reconstruction](fifteen/walsh.py) · [Executable circuits](../artifacts/campaign15/walsh.json)

Keep the 242 raw schedules and 350,457 suffix boundaries. Extend [XIV](campaign14.md#d-feeding-a-new-walsh-form-back-into-raw-gates) to two distinct new live values per tested raw producer, identified up to sign. A gate can add, subtract, double or exactly halve a wire in the scaled integer coordinates. The first new value $x$ uses old wires. The second $y$ can also use $x$. Old gates may be rederived using one or both new wires. Demand an acyclic ordering of the whole graph. Cases with fewer new live values have the XIV bound.

Enumerate every old-parent equation for each new value and reverse the equations for replacement recipes. Also enumerate every relation $y=\pm x\pm u$ with an old wire $u$, and the doubling and halving relations between the two new values. The equations give all replacements involving both. Independent old-parent starts can be ordered by value. For a gate with only one old-parent equation, a live consumer must request it directly or participate in a relation involving the other new form, since feeding back into its only parents would be cyclic.

Group demands by old noninput mask and up to two missing names. Retain the cheapest tail in each group. Both extra gates must be live, so charge at least two plus the required old gates, then strengthen the bound with both full ancestor sets after topological sorting. Discard scores above 28. Any total of 55 would need one individual score at most 27, because the two assigned raw requirements separately lower-bound the union costs.

The enumeration generated 259,463,456 variants, rejected 226,834,942 cycles and retained 32,628,514 acyclic variants. It evaluated 1,103,043,116 qualifying live requests. The minimum stays **28 per arm and 56 overall**. One witness uses a dependent second value with three live replacements. Another uses four replacements. Both symmetric and single-augmented circuits replay with the sixteen final scale restorations present and uncharged. Mixing the raw input halves before the interface remains outside this model.

## E. Bounded probe intervals

[Policy and prices](fifteen/execution.py) · [Streams](../artifacts/campaign15/execution.json) · [Forward yields](../artifacts/campaign15/primes.json)

Choose a maximum interval of five batches from XIV's retrospective five-batch result before generating fresh streams. The initial probe occurs at batch zero. On the twelve archived streams let $C(i,j)$ charge the four-input probe of both orders at $i$, followed by that decision's batch costs through $j-1$. Minimize the sum by dynamic programming over all previous probe times with $1\le j-i\le5$. Include the terminal boundary 24 in the gap constraint. This limits the time between observations. A probe can still fail to recognize a shift.

The fitted schedule $0,4,9,14,19$ costs 431,985 on XIV. Freeze it on seeds 15001 through 15012, with changes after 8, 13, 16, 7, 10, 14, 9, 11, 15, 12, 6 and 17 batches respectively. Use XIV's two widths, six distribution pairs, 16 training inputs, 24 independent batches of 64, four additional observations per probe and 10% acceptance rule. The verifier checks the two orders on all inputs and charges the probes actually used.

| Policy | Fresh nodes |
|---|---:|
| First batch only | 445,782 |
| Every batch | 476,468 |
| Every 4 | 429,885 |
| Every 5 | 427,727 |
| Every 6 | 431,375 |
| Every 12 | 433,269 |
| Fitted, maximum interval 5 | **425,326** |

This is a saving of 2,401 nodes against regular five-batch probing on this sample. The fitted policy changes decisions on four streams. The archive separates measured timings from node charges.

### Prime-yield checks

Freeze the union shortlist from start 624. Refresh the other shortlists using divisibility by primes through 31 on each new 32-input block. Verify the sixteen selected constants per method and confirm the hits by an independent segmented sieve.

| Degree | Start | Frozen | Single | Pair | Union | Spectral |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 656 | 93 | 100 | 91 | 96 | 16 |
| 4 | 688 | 83 | 84 | 77 | 84 | 21 |
| 5 | 656 | 72 | 74 | 76 | 76 | 57 |
| 5 | 688 | 82 | 86 | 85 | 85 | 46 |

Refreshed union wins all four comparisons with frozen here, reversing XIV. The direction of that comparison has varied across campaigns.

## Reproduction

Use the checked-in prerequisites from earlier campaigns, Python 3.11 or later and a C++17 compiler. Run at repository root. The hybrid emitter reads the newly generated compiler archive. The numerical seed for the Fox H proof is embedded in the checker. All proof bounds use rational arithmetic. Timings are machine dependent and stored separately.

```sh
d=$(mktemp -d)
for p in search compiler hybrid transport matrix walsh execution primes digits rdic union wires fox
do
  python -B -m composition.campaign15 "$p" --inputs "$d" \
    --seconds "$d/$p-seconds.json" > "$d/$p.json" || exit 1
  cmp "$d/$p.json" "artifacts/campaign15/$p.json" || exit 1
done
python -B -m unittest -v test_composition15 test_composition14 test_wire_powers \
  test_composition13 test_label_pilot test_composition12 test_composition11 \
  test_rdic_fox_pilot test_composition10 test_composition9 test_digit_pilot \
  test_composition8 test_composition7 test_parsimony test_composition6
```

All 13 result files reproduced byte for byte. The 13 new tests and 141 regression tests passed.

## Next experiments

1. Permit newly prepared three-letter forms in hybrid dots and price shared subexpressions with the core. Test whether any full 66-addition program admits a cheaper joint rebuild.
2. Seek finite-field obstructions on non-induced overlap graphs. On the remaining matrix masks, complete the one- and two-dimensional productive supports by testing singleton extensions.
3. Test an early mixed-input Walsh gate. Compare fixed probe schedules against a bounded interval chosen from the most recent probe outcome.
4. Isolate why the existing RDIC functionals miss base 53. Compare the shared decision graph with direct evaluation when only a few masks are queried.
5. For unequal records, settle the intermediate allowances beyond two copies on nonuniform groups. Determine whether five-mode product collisions can use rational profiles.
