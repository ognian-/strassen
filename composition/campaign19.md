# Campaign XIX · Recovering order prices and three Walsh outputs

19 December 2026 · [Scope from XVIII](campaign18.md#recommended-next-experiments) · [Associahedra and chiral extension](campaign19_plan.md) · [Arithmetic report](campaign19_math.md) · [Walsh proof](campaign19_walsh.md) · [Driver](campaign19.py) · [Archive](../artifacts/campaign19) · [Tests](../test_composition19.py)

**Calibrated Jones order comparisons span all 89,088 coordinates on the original failure family.** Outside that family 576 more realized masks raise the certified dimension to at least 91,968 for both charge models. On sixteen leaves two known Walsh rows supply enough parity information to recover a third ordered target in thirteen linear bits. The rotation test transferred poorly to new placements.

| Line | Outcome |
|---|---|
| A · Compiler | Signed parents through support four preserve all 511 price curves |
| B · Overlaps | 14,490 graphs on the two eligible lifts, with every section decided |
| C · Binary rank | 433,834 exclusions among 6,374,082 fifteen-slot windows |
| [D · Early corrections](campaign19_walsh.md) | 56 core gates remain optimal for forests of up to three mixed gates |
| D · Ordered trees | 78,400 third targets priced. No two indistinguishable targets in the sample share a winning tree |
| E · Validation | The selected six-batch probe interval beats the fitted period nine on fresh streams |
| [F · Digits and RDIC](campaign19_math.md#f-four-added-bases-and-rdic) | 338,030,971 strict four-base gains. Exact transfer test for the base-92 identity |
| [G · Directions](campaign19_math.md#g-shortest-example-in-a-two-position-family) | Thirteen copies are necessary and sufficient for an endpoint gap in the specified family |
| [H · Fox H](campaign19_math.md#h-three-orders-are-sharp-for-six-nonnegative-real-modes) | Three orders recover six-mode nonnegative real products. Two admit a strictly positive collision |
| [I · Unions](campaign19_math.md#i-sharing-lifted-states-across-arriving-unions) | 61,440 exact evaluations using 23,670 shared states |
| J · Jones and currents | Exact calibrated rank on the original family. Six bits per intermediate current suffice in the four-label test |

## J. Jones comparisons and chiral operations

### Closing the 472-dimensional gap

[Tuple constructions](nineteen/variations.py) · [Elimination](eighteen/rank.cpp) · [Ranks and new masks](../artifacts/campaign19/variations.json)

Follow [XVIII's realized family](campaign18.md#exact-dimension-on-a-realized-family). Label the fourteen tests starting at one. A charged node with consumer set $U$ is paid precisely if the first test in $T=F\cup U$ belongs to $U$, where $F$ is the tuple's failure set. This includes a first consumer that fails. The coefficients $a_{T,i}$ sum the charges of records with this support and $i\in U$. Differences within each $T$ are independent coordinates of the order price modulo constants, by adjacent swaps and inclusion–exclusion. The unrestricted dimension is 98,305. All rank statements here concern linear recovery of **all comparisons**. Selecting one winner can use less information.

There are 14,336 masks meeting $\{4,5,11\}$. This family is upward closed, so its possible supports have total dimension $\sum_T (|T|-1)=89,088$. The [XVIII private variations](../artifacts/campaign18/variations.json) change the singleton charge for each failed label except 4, 6 and 9. There are 80,896 nonzero changes and 79,360 independent directions after centering. To quotient them out, omit those movable coordinates and take differences from the largest remaining label on each support. This leaves 9,728 coordinates. We rechecked the private mask and counts against the prior certificate.

Keep the original tuple per mask and add alternatives where at least two of 4, 6, 9 fail.

* For masks meeting 4 or 5 use the small construction at scales $2^{12}$ and $2^{150}$. Choose $a=1,2,5$ according to failures 6 and 7. Use $(m_0,\ell)=(1,1)$ or $(1,2)$ for $a=1$, $(7,4)$ for $a=2$ and $(47525,9701)$ for $a=5$. The latter two satisfy $m_0^2-(a^2-1)\ell^2=1$. Change $m$ by the scale when test 9 should fail. The construction solves for $p,z,y,q$ before assigning the slack variables. The executable gives all 26 coordinates.
* For masks avoiding 4 and 5 but failing 6 and 9 use the large construction with $w=5$, $e=32+9w$. Obtain $o,Y$ by taking the $e$-th power of $e+1+\sqrt{e(e+2)}$ and set $a=Y/e-1$. The code checks divisibility. The choice of $x$ controls the branch for 11.

For every one of the **29,184** tuples, check nonnegativity and all fourteen actual failure indicators. Recompute the operand charges using the frozen [IX calibration](../artifacts/campaign9/calibration.json). Elimination modulo 1,000,000,007 gives rank 9,728. A nonzero minor over the finite field certifies the same lower bound over the rationals. The matching coordinate count proves equality. Thus calibrated and width profiles both fill the original 89,088-dimensional comparison space.

### Avoiding 4, 5 and 11

Project onto supports avoiding the triple, so the preceding profiles vanish. Realize **all 512 masks** here containing 6 and 13 via the large branch with $x=1$ and $w=0,5$. Also raise individual private inputs by $2^{2048}$ when their sole test already fails. The mask checks are repeated for each change. These 512 masks form an upward-closed family within the projection. Width and calibrated rows each reach the full 2,816 dimensions there.

A second construction uses $e=0$, $a=x=o=1$, $y=3$ and six binary choices. It gives 64 distinct masks avoiding 6 as well as the original triple. On the combined 3,648 profiles the projected matrices have 3,264 active columns and rank at least 2,880 in both models. Adding the first family gives **91,968**. The unrestricted realized rank remains between this lower bound and 98,305.

### Direct construction, updates and planning cost

[Encoder and benchmark](nineteen/comparisons.py) · [Prices, plans and ties](../artifacts/campaign19/comparisons.json) · [Measurements](../artifacts/campaign19/comparisons-seconds.json)

Use seed 19190 for eight fresh batches of 48 tuples each. Test box, late, shift, mixed and four perturbation batches, each with width and calibrated charges. For each $(F,U,c)$ add $c$ to the descending-order reference if $\max T\in U$. For $i\in T$ below the maximum, add
$$
 c([i\in U]-[j\in U])
$$
where $j$ is the maximum for the anchor representation and the next larger element of $T$ for the adjacent one. The latter is the [support-resolved simple-pole difference](campaign19_plan.md#3-exact-recovery-of-jones-order-prices). Delete by negating the same updates. Replacing the first row by the last gives precisely the packet obtained by rebuilding.

Send sorted position and signed value arrays with a terminal position if $2s+1<98,305$ for $s$ nonzeros. Otherwise use dense values. All primary packets choose sparse. Independent small tests force both branches. The following byte totals exclude the reference price, format indicator and working arrays. A dense vector always costs 393,220 bytes. Telescope adjacent differences with the last coefficient set to zero. A subset sum supplies each transition, then the subset solver recovers cost, lexicographically first optimum and tie count. All three exact methods agree in every case.

| Planner | Bytes across 16 runs | Median build ms | Median solve ms | Median replacement ms | Median traced peak bytes |
|---|---:|---:|---:|---:|---:|
| Greedy | 0 | 4.73 | — | — | 1,705,520 |
| XVIII sparse prefix | 9,400,656 | 162.73 | 82.12 | — | 10,545,036 |
| Greatest label | 129,808 | 5.75 | 204.33 | 0.57 | 7,767,812 |
| Adjacent | **127,088** | 5.73 | 204.46 | 0.58 | 7,769,502 |

The median shared acquisition time was 17.21 ms, plus 20.61 ms to compute calibrated charges. Each reported timing takes the median of three repetitions per case, then the median across cases. Greedy includes planning in the first column of times. Replacement includes repacking. Measure Python allocation peaks in a separate run, including the solver and replacement where applicable. These are local timings. Smaller transmitted arrays still require substantial working storage at decode time.

All eight primary calibrated prices tie greedy, so there is no positive saving to amortize. Exact planning improves the width charge in all four perturbation cases. For a separate stress test we chose a consecutive seed block after seeing profitable perturbations. Keep all ten calibrated batches from seeds 190000 through 190009, including eight ties. This is a break-even example, excluded from the held-out comparison. Divide extra build and solve time above greedy by the calibrated saving in model nanoseconds per use and round up.

| Seed | Saving per use | Prefix reuses | Anchor reuses | Adjacent reuses |
|---:|---:|---:|---:|---:|
| 190002 | 3,488 | 71,308 | 57,177 | 57,318 |
| 190006 | 444 | 541,578 | 448,794 | 449,001 |

### Repeated labels and slot changes

[Current checks](nineteen/chiral.py) · [Counts and trade](../artifacts/campaign19/chiral.json) · [Beilinson–Drinfeld construction and sources](campaign19_plan.md#2-four-representations-and-a-chiral-operation)

Use the universal level-zero current algebra from the assessment. The simple-pole coefficient on two currents is the matrix commutator. For each nonempty $U\subseteq T$ on four labels use
$$
 L_i=\begin{pmatrix}1-[i\in T]&[i\in U]\\0&1\end{pmatrix}.
$$
There are $3^4-2^4=65$ such records. Evaluate every planar bracketing of every word of two through five slots. As the commutative control check ordinary pointwise survival on every failure mask, including repeated labels. The four representations in the assessment each give this survival test with labels retained.

If both children are brackets, their commutator vanishes because each is a multiple of $E_{12}$. For a comb, let $D$ be its distinct leaf labels. If its deepest pair starts at zero-based slot $r$, take that ordered pair $(i,j)$, reversed when $r$ is odd. The coefficient is
$$
 [D\subseteq T]([i\in U]-[j\in U]).
$$
Each attachment from the left reverses sign. Equal deepest labels give zero. This supplies a composable intermediate symbol, either zero or $(D,i,j)$. Two different nonzero symbols are distinguished by a minimal supporting $T$ and singleton consumers. The full alphabet on $m$ labels has $1+m(m-1)2^{m-2}$ entries, giving **49 symbols, six fixed bits** at four labels. Sending all four internal results on five leaves costs 24 bits with this code, given the labelled leaves and the tree. The count excludes arithmetic on charges.

| Slots | Bracketed words | Zero | Formal symbols | Distinct summed values |
|---:|---:|---:|---:|---:|
| 2 | 16 | 4 | 13 | 13 |
| 3 | 128 | 32 | 37 | 21 |
| 4 | 1,280 | 512 | 49 | 29 |
| 5 | 14,336 | 8,192 | 49 | 29 |

Here the test price of a record is the integer encoding of its consumer mask. Keeping one sum per exact $T$ distinguishes all 49 symbols. Summing those entries loses 20 distinctions at five slots. With price $|U|$, symmetry cancels every support separately. For the [degree-thirteen trade](campaign18.md) the first distinguishing summed bracket still has arity fourteen, with differences $-2,-31$ for tests 5 and 11 under unit and memoized node charges.

Inserting a two-leaf bracket into each slot of each four-leaf tree gives 20,480 labelled cases. Off the deepest pair 12,288 vanish, another 2,048 vanish by repetition, and 6,144 remain live as formal symbols. With the Walsh matrix-unit currents of the assessment, all 360 disjoint contractions commute, including 72 with both brackets nonzero. All 360 overlapping triples satisfy the three-term Jacobi relation across all 120 permutations. A further 2,025 substitutions check the oriented Koszul coefficient under a linear change of two labels. These checks concern the specified current coefficients. They do not establish factorization for a new chiral algebra. No intermediate symbol is counted as a free matrix multiplication output.

## D. Sixteen-leaf Walsh transfer

[Three early corrections and their lower bound](campaign19_walsh.md) · [Steiner solver](nineteen/trees.cpp) · [Messages](nineteen/trees.py) · [Tree witnesses](../artifacts/campaign19/trees.json)

### Recovering a third target

Use XVIII's sixteen rooted binary shapes and two first targets $p$ per shape. With seed 1916 choose a second target $q$ at Hamming distance eight in normalized signs. For every possible third target $z$, the word $z\oplus p$ has four ones on each of the two octets determined by $p\oplus q$. This is equivalent to distance eight from both known targets. These choices give precisely three ordered Walsh rows under a common signed permutation of columns, since each joint pair of relative signs occurs four times. Identify complements, leaving $\binom84^2/2=2450$ targets per configuration.

Normalize $z\oplus p$ to zero at leaf 15. In each octet omit its first position as well, recovering its bit by even parity. This sends **13 relative bits**. The two even-parity equations and quotient by complement are invariant under relabelling. The coordinate implementation chooses reference leaves. Thirteen is optimal for a linear message that recovers the third target given just $p,q$. Every even word on eight bits is the difference of two weight-four words. For weight $2j$ split its support into two sets of $j$ elements and give both words $4-j$ common positions outside it. Thus the differences fill the dimension-thirteen quotient, so no nonzero kernel is possible there. Nonlinear indexing takes twelve bits. These counts concern full recovery before using the extra shortest-path measurements.

### Sharing an optimum

The 32,768 vertices are signs modulo complement. A move flips a proper clade whose leaves agree. For $S\subseteq\{0,p,q\}$ let $D_S(v)$ be the minimum cost of a connected tree through $S$ and $v$. Start with single-source distances. For larger sets, minimize $D_A(v)+D_{S\setminus A}(v)$ over nontrivial splits and take the shortest-path closure. Splitting at a branch vertex of an optimal tree proves this recurrence. Read the cost at $v=z$. Backtrack every tight split and edge. For equal prices another target shares a winning tree exactly when it occurs in this backtracking, since a common tree includes both targets. The executable replays one concrete tree per configuration in the original clades.

Group targets by distance from zero and all labelled first moves of shortest paths, as in XVIII. Here every group enters the check. Four shapes fit the measurements and twelve are held out.

| Configurations | Classes | Indistinguishable pairs | Unequal price | Common optimum |
|---|---:|---:|---:|---:|
| 8 fit | 16,047 | 15,440 | 3,122 | 0 |
| 24 held out | 45,873 | 75,937 | 18,505 | 0 |

Given these additional measurements, minimize the number of fixed raw positions that hit every conflicting difference. The ten fitted positions miss five distinct differences on held-out shapes. Refitting on those shapes takes twelve positions. This is a sample result. The thirteen-bit construction works without a fitted list.

### Associahedral rotations

[Interval updates and fit](nineteen/rotations.py) · [Edge data and complete curve](../artifacts/campaign19/rotations.json) · [Historical inputs](campaign19_plan.md#1-what-to-carry-forward-from-poly_complex)

Use the Walsh interval currents of the assessment. A flip of consecutive blocks $A,B,C$ replaces $A\cup B$ with $B\cup C$, so the XOR of proper clades changes by $A\cup C$. The parity update from this set agrees with full recomputation. For endpoints $i<j<k<h$ the update to a probe uses the XOR of its four prefix values. Choose 17 prefix vectors using the fifteen letters $(a,a^3)$ for $a=0,\ldots,14$ in the binary field with modulus $t^4+t+1$, with an additional zero at each end. No four distinct positions have zero XOR, checked on all 2,380 choices. Consecutive differences define eight even probes. This guarantees detection of a single rotation, independently of prices.

Price all 14 adjacent rotations per configuration on all 2,450 targets. Fit a subset of the eight bits for each budget by minimizing missed changes, then maximizing skipped ties on the first 112 edges. Freeze it and check all 336 other edges. There are 38,951 training and 123,435 held-out price changes. Each skipped comparison below was priced exactly to audit the decision.

| Bits | Held-out optimizations proposed to skip | Actual ties among them | Missed changes |
|---:|---:|---:|---:|
| 3 | 63,700 | 58,239 | 5,461 |
| 4 | 19,600 | 18,484 | 1,116 |
| 5 | 9,800 | 9,265 | 535 |
| 6, 7 or 8 | 0 | 0 | 0 |

The four-bit fit had no training misses because it flagged every training comparison. No tested choice provides useful safe skips on the held-out panel. The interval update remains a check on the change of tree. We retain exact pricing.

## C. Fifteen-slot binary windows

[Census](nineteen/population.cpp) · [Sorted strata and sample masks](../artifacts/campaign19/population.json) · [Nested projections](nineteen/matrix.cpp) · [Per-window decisions](../artifacts/campaign19/matrix.json)

On the [same thirteen ordered hosts](campaign18.md#c-all-remaining-binary-windows) over $\mathbb F_2$, test whether fifteen selected products could be replaced by fourteen. All $13\binom{23}{15}=6,374,082$ masks enter the first pass. Independence of all 23 companions on each cut is checked before computing ranks from coefficient rows. Group by host and sorted flattening-rank triple.

| Largest rank | Population | First exclusions | Sample from remainder | Extra exclusions | Unresolved population |
|---|---:|---:|---:|---:|---:|
| Eight | 2,641 | 0 | 803 | 0 | 2,641 |
| Nine | 6,371,441 | 432,668 | 4,096 | 1,166 | 5,937,607 |
| Total | 6,374,082 | 432,668 | 4,899 | 1,166 | **5,940,248** |

**First pass.** For a cut whose internal rank-one products span $r\ge3$ dimensions, a covering basis can include $r$ independent internal products by basis exchange. Kill the span of their factors on one side at a time, lowering the product budget to $14-r$. Reapply the [XI quotient test](eleven/fast.cpp) on an untouched cut. Excess dimension, failure to be spanned by internal products at zero slack or failure of the exact one- or two-dimensional extension test excludes the window.

**Sample.** Reset the MT19937 generator to seed 1901 for each host. Take up to 64 surviving masks per sorted triple by partial shuffle. For each mask try at most 24 ordered pairs of forced projections. By the same exchange argument one can force either factor of an internal rank-one matrix. After projecting, recompute the internal products and force again. A failure at budget twelve on any cut excludes the original mask. Passing these tests leaves the mask unresolved. The sample is stratified and gives no estimated population total.

On a nine-dimensional cut the quotient of a twelve-product cover has dimension at most three. With internal rank below five, apply [XI's repeated-label test](eleven/cover.cpp). At ranks five or six apply [XVIII's productive and isolated label tests](eighteen/internal.cpp). For rank five with only isolated labels left, the four-dimensional relation space on the seven nonzero binary labels maps isomorphically to the cut modulo internal products. The three lines through one point are independent there. Thus for a candidate representative $p$ the matrices $w$ in the cut with $\operatorname{rank}(w+p)\le2$ must span at least three dimensions modulo the internal products. Another rank-one representative of that isolated class differs by an internal combination, so it can be substituted in a cover containing the internal basis. Use this incident-line condition before the expensive extension test even when the rank-at-most-two points fail to span the cut.

Of 41,872 projection pairs, 2,154 low-internal-rank and 618 higher-internal-rank cuts entered these routines. The incident check pruned 6,046 of 6,867 candidates on the new branch. Every resulting exclusion there was replayed with that filter disabled. As a positive control on every sample, remove the last term and run the first pass on the remaining known cover. Split one of its terms into two nonzero products with common second and third factors, restoring fifteen slots with a known fourteen-term solution. All 4,899 controls pass, including 82,851 ordered projection pairs.

Each archived sample row gives the mask, reason, projection pairs, low and high cut counts, incident attempts and prunes, then the planted pair and two cut counts. Reason zero is undecided. Code 2 accounts for 1,114 failures of the repeated-label extensions. Codes 6 and 8 account for 38 failures of the rank-three line search and 14 of the remaining isolated-label search. This is a local substitution experiment. No unrestricted matrix multiplication rank bound follows.

## A. Signed output parents through support four

[Price search](nineteen/compiler.py) · [Shared closure](six/overlap.py) · [Curves and circuits](../artifacts/campaign19/compiler.json)

Add every signed four-letter form up to overall sign to XVIII's pairs, triples and target subforms. For a required vector $w$ and signed first parent $a$, look up the orientation of $w-a$ and accept the pair once in index order. This builds the same rule lists on demand as exhaustive parent pairing. Use the existing closure and live circuit reversal. With $m$ requested outputs and $r$ product rows, each distinct nonunit target up to sign requires a gate and reversal adds $r-m$.

On 41 hosts and 511 nonempty masks, 17,415 core requests attain the lower bound. The remaining requests reduce to 1,300 distinct price searches visiting 3,568 states. None improves. Replay all 15,568 multiple-hit patterns with 960,844 retained plans, 875 output syntheses and 5,634 input evaluations. All 511 envelopes agree with XVIII. The 59 shared winning programs and the example are checked for live operations, price and all 81 ordered matrix-unit inputs. These are claims within the specified menus and search alphabet.

## B. Eight-vertex overlap deletions

[Survey](nineteen/transport.py) · [Graph masks and seeds](../artifacts/campaign19/transport.json)

Start with the nine lifts used in XVIII. Select eight equal-dimensional vertices and remove zero through three induced edges, or keep all nine vertices and remove exactly four edges. Require connectivity and a cycle. Two lifts qualify. Apply the [XIII section reductions and gluing checks](thirteen/transport.py). Counts of outcomes are over compatible reduced sections, so one graph can contribute several or none.

| Lift | Vertices | Graphs | Verified frames | Lost injectivity |
|---|---:|---:|---:|---:|
| 107 | 8 | 4,194 | 2,902 | 40 |
| 107 | 9 | 3,051 | 480 | 8 |
| 364 | 8 | 4,194 | 3,234 | 224 |
| 364 | 9 | 3,051 | 480 | 40 |

A positive code is a replay seed. Zero records loss of injectivity in the quotient by overlap and section identifications. Code $-1$ would denote exhaustion of the thirty-seed search without a conclusion. No section returned it.

## E. Paid validation and prime checks

[Rule](nineteen/execution.py) · [Streams](../artifacts/campaign19/execution.json) · [Forward checks](../artifacts/campaign19/primes.json)

Rank periods 1 through 24 on the 48 streams of XIV through XVII by charged node count. Inspect them in that order on the twelve XVIII validation streams, stopping after three consecutive failures to improve the best validation price. This tries $9,8,15,6,14,16,17$ and selects six. On fresh seeds 19001 through 19012, including the initial training charge and the probes themselves, the results are as follows.

| Rule | Charged nodes |
|---|---:|
| Every batch | 470,805 |
| Once | 434,082 |
| Training winner 9 | 424,574 |
| Validation choice 6 | **420,662** |
| Hindsight choice 15 | 414,835 |

For the prime experiment freeze the union-selected shortlist from start 880 in XVIII. Score 16 constants across 32 inputs at each new start. Unscreened trial division on every shortlist agrees with an independent segmented sieve. The oracle selects the best 16 constants after seeing the whole window.

| Degree | Start | Frozen | Singles | Pairs | Union | Spectral | Oracle |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 912 | 98 | 99 | 88 | 92 | 14 | 116 |
| 4 | 944 | 85 | 83 | 88 | 90 | 21 | 116 |
| 5 | 912 | 71 | 71 | 75 | 74 | 55 | 113 |
| 5 | 944 | 75 | 80 | 76 | 76 | 37 | 113 |

## Reproduction

Run at repository root with Python 3.11 or later, a C++17 compiler supporting 128-bit integers and the earlier campaign archives. The driver calls g++. Keep the population before the matrix sample. The assessment's pilot has a separate replay in [the plan](campaign19_plan.md#reproduction).

```bash
out=$(mktemp -d)
for panel in compiler transport population matrix walsh execution primes digits rdic union fox wires trees comparisons variations chiral rotations
do
  python -B -m composition.campaign19 "$panel" --inputs "$out" \
    --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
  cmp "$out/$panel.json" "artifacts/campaign19/$panel.json" || exit 1
done
python -B -m unittest -v test_*pilot.py test_composition*.py
```

All seventeen deterministic outputs reproduced byte for byte. Timings and traced memory are separate. The eighteen new tests and 292 earlier tests passed. Ten optional earlier tests were skipped under the default corpus and slow-test settings. The tests include independent small alphabet enumeration, binary rank and graph replays, exhaustive parity decoding on fresh octets, direct prices on all orders of five labels, density and replacement controls, and checks on the original digit observations.

## Recommended next experiments

1. **Jones and unions.** Start with the 384-dimensional difference between active columns and the rank certificate on the new projected family. Seek more arithmetic scales and masks avoiding 4, 5, 6 and 11. Test sparse transition updates through the solver, including changes to the first consuming panel and to the optimal order.
2. **Walsh and currents.** Test pricing changes with a specified placement and local subtree information, since the current rotation bits gave no safe reduction on held-out shapes. Compare a rank-based twelve-bit third-target code to the equivariant parity quotient. Extend the correction model to one gate with two mixed parents. Retain the disjoint and overlapping contraction controls.
3. **Matrix and compiler.** Finish the 2,641 rank-eight windows first with a budget-twelve rank-eight test. Extend forced projection coverage per rank-nine stratum. Try joint input and output choices where the signed output alphabet alone is exhausted. For overlap transport remove four edges at eight vertices and five at nine.
4. **Arithmetic and directions.** Study rank drops of the two-order six-mode product matrices outside height four. Vary one cyclic profile in the two-free-position direction test. Try five added digit bases through a staged strict-witness screen and test a different RDIC dual under row deletions. Hold the six-batch rule fixed on fresh streams and continue independent prime verification.
