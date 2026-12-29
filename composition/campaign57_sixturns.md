# The smallest paid return can depend on two dates together

[Predictions](fiftyseven/sixturns.md) · [Population tables](../artifacts/campaign57/sixturns.json) · [All separate prices and braid lifts](../artifacts/campaign57/turncost.json) · [Joint prices](../artifacts/campaign57/turnjoint.json) · [Single tuples and pins](../artifacts/campaign57/tupleturns.json) · [Checks](../test_composition57_sixturns.py)

**Six units suffice to recover every one of 120 unknown assignments and come home.** Record the joint histogram at dates 2, 4 and 5. Swap the third and fourth moving slots, take the histogram at date 4 alone and undo the swap. Each requested date costs one, as does each adjacent exchange. The four dates purchased across these two settings do more than four separately averaged observations at those settings. Install a half-turn mark for one additional unit and this same route recovers the sign too. The inverse exchange restores the braid frame. Two positive crossings leave the same readings and a nontrivial braid.

## A frozen prediction beyond five steps

Use the vertices $2,3,5,7,11,13$. At vertex $p$ choose one of the $p-1$ nonzero phases $u_p/p$ uniformly. Take each step as the positive residue of the phase difference from a vertex to its successor. This gives exactly 5,760 records on layers $6,15,35,77,143,26$ closing in a whole number of turns. Keep 6 first. The mark restricts it to the positive sixth. For an order of the other slots write $F_j$ for the floor of the accumulated sum at date $j$. For negated steps on a fixed population $F_j$ becomes $j-1-F_j$ before the end and $6-F_6$ at the end since no proper nonempty subcollection closes. A reversed traversal with negated steps therefore has floor $F_{6-j}+j-F_6$ for $0<j<6$.

| Marked prefix | Counts at date 2 | Counts at date 3 |
|---|---|---|
| 6, 35, 15 | 2,400 and 480 | 840, 1,920, 120 |
| 6, 77, 15 | 2,400 and 480 | 792, 2,016, 72 |

Both predictions held. In the first position after 6, steps of 35 and 77 independently exceed five sixths on 4 of 24 and 10 of 60 choices. At date three the runs have different shared endpoints. The [five-step enumeration](campaign56_crossingdate.md) before the additional vertex already gives the ratio of counts. The extra choices multiply both populations by 12, and appending any chain of fresh prime vertices after 11 works the same way. More generally the sum modulo one of a connected run depends only on its endpoints. The sum of **positive** representatives also includes its internal carries. Discarding the lifts changes the experiment.

There is a stronger tie. Use $6,35,77,15,143,26$ and $6,77,35,15,143,26$. From the third date on the prefix sets agree, so the floors are identical pointwise. At the second date 816 marked tuples change, with no change to the marginal. Every date separately agrees. The maximum absolute bin difference of the **joint** record is 22. The old five-step control gives 68 changed tuples and a joint gap of 2. Thus joint winding never needed an explicit address for every underlying generator, but averaging at each date discards a usable distinction.

## Paying separately

The slots can be adjacent-swapped only after the fixed first edge. Each experiment starts with the complete population at the chosen setting. The unknown assignment of layers to moving slots is constant. A nonadaptive route must distinguish every two assignments. In the table $e$ bounds independent integer count errors in every bin of every reading. The losses column allows the indicated number of entire **distinct** scalar readings to disappear with location disclosed. A reading here is one date histogram on a specified subset of slots, and this first price prohibits buying that subset twice. Prices include installation.

| Steps | Mark | $e$ | Losses | Static | Open | Closed |
|---:|:---:|---:|---:|---:|---:|---:|
| 5 | no | 0 | 0 | 4 | 11 | 16 |
| 5 | yes | 0 | 0 | 5 | 8 | 11 |
| 5 | no | 0 | 1 | 6 | 15 | 18 |
| 5 | yes | 0 | 1 | 7 | 11 | 13 |
| 5 | no | 0 | 2 | impossible | impossible | impossible |
| 5 | yes | 0 | 2 | 10 | 18 | 22 |
| 5 | yes | 1 | 0 | 5 | 12 | 17 |
| 6 | no | 0 | 0 | 3 | 6 | 9 |
| 6 | yes | 0 | 0 | 4 | 7 | 10 |
| 6 | no | 0 | 1 | 4 | 10 | 12 |
| 6 | yes | 0 | 1 | 5 | 11 | 13 |
| 6 | no | 0 | 2 | 6 | 14 | 18 |
| 6 | yes | 0 | 2 | 7 | 15 | 19 |
| 6 | no | 1 | 0 | 4 | 11 | 16 |
| 6 | yes | 1 | 0 | 5 | 12 | 17 |
| 6 | no | 23 | 0 | 8 | 22 | 28 |
| 6 | yes | 11 | 0 | 9 | 23 | 29 |

In six steps there are exactly 60 indistinguishable pairs of assignments at $e=24$ unmarked and at $e=12$ marked, even with every setting available. Two count vectors are separable exactly when their maximum coordinate difference exceeds $2e$. Even if the total has to be exact, a common midpoint can be made integral by rounding half-integer entries equally up and down. This is possible because both original totals agree.

[The incidence reduction](fiftyseven/sixturns.py) forms the clause of all separating queries for each unordered assignment pair. Delete redundant supersets. With $r$ losses the chosen panel must hit each clause at least $r+1$ times. [The enumeration](fiftyseven/_turncost.cpp) tries every subset of the remaining queries. A selected query is essential exactly when some tight clause contains it. Travel cannot become cheaper by requiring a superset, so inclusion-minimal covers suffice. At six steps with exact counts the same 30 clauses remain with and without a mark. At zero, one and two losses there are respectively 1,217, 7,562 and 20,167 minimal panels, falling into 18, 91 and 211 relabelling classes. This explains why the mark reverses its economic role between five and six even though it still refines the observations at home.

### A closed travel formula

Fix an order of the prefix queries. A pair of slots has a forced relative order at a date if exactly one of the two belongs to that prefix. Delete the other dates for this pair. Count the sign changes in the forced order, cyclically for a closed trip. Sum over pairs. This is the exact travel price **with free initial layout**, or with the home layout inserted as a full set of comparisons at either required end. For the present problem changing initial layout is free by simultaneously relabelling the whole cover since every assignment must be recovered.

Every change requires a crossing. To attain the bound, shift the required subset to the front by stable adjacent swaps at each step. An unconstrained pair keeps its previous order. For an open tour choose the initial layout by stable partitions in reverse chronological order so that every pair initially has its first requested order. For a closed tour initialize by applying the partitions once in forward order. Every pair starts in its last forced order. Reapplying the partitions restores the whole layout. This proves attainment even on lists with overlapping requirements.

The price search enumerates query orders modulo cyclic choice of first query on return. For each unfinished pair it looks at the two possible remaining signs. If both remain, at least one further change is required, and two on return to the same sign. If just one remains, include travel from the last required sign and, on return, back to the first. With neither remaining, include only the return. The sum gives a valid pruning bound. [Route reconstruction](fiftyseven/turncost.py) uses the sign of a crossing that increases inversion number positively and the opposite negatively. At each position the positive lift of a reduced word for the current permutation realizes this rule by the adjacent braid relations. The signed lifts telescope. Every recorded closed witness is also checked by the actual free meridian substitutions. A positive-only nonempty closed motion cannot restore the frame since its exponent sum is positive. If signs are hidden, order and floor readings cannot certify which lift was executed.

## A histogram that carries intermediate dates

On six steps $F_5=F_6-1$. The informative dates can be taken from 2 through 5. At a fixed setting the full joint record identifies exactly 60 classes in either population. The last two labels can always be exchanged because $F_5$ repeats the final winding. Thus the remaining ambiguity at home is **exactly** that transposition. The [calculation](fiftyseven/turnjoint.py) tries every nonempty subset of these dates as one instrument. One experiment retains a joint histogram within the setting. Histories have no identifiers across different settings. The following prices exclude installation.

| Protocol | Open | Closed |
|---|---:|---:|
| One price unit for the entire four-date package | 3 | 4 |
| All four dates compulsory, charged individually | 9 | 10 |
| Any joint subrecord, charged per date | 5 | 6 |
| Only separate histograms | 6 | 9 |

The same first three prices hold if the mark persists and an unknown common sign acts **after** marking. For every nonempty date subset the positive and negative families of marked histogram colours are disjoint. The unmarked sign is unobservable by the bijection negating every phase. Reinstalling a mark **after** applying the unknown sign would also erase that orientation. Static acquisition at individual prices needs at least three dates because fewer membership bits cannot give five distinct slot names. Separate queries at date four attain three, including with persistent mark and a sign to determine.

For each query store the pairs of assignments still tied, including both orientations when requested. Intersect along a path. Consecutive exact measurements at one setting may be joined at the same or lower fee. Enumerate the permutations and adjacent exchanges with a budget, rejecting a state already exhausted with at least that much remaining budget. The lower bound adds home distance and one more reading if any ties remain. Renaming permits the first experiment at home. In the closed case rotate the route to a measurement first. This gives the table independently of the separate-panel calculation. For the optimum closed path the subrecord at dates $2,4,5$ has 30 colours before the exchange, or 60 including orientation with mark. The one reading at date four in the new setting completes the separation.

The [extension to erased dates](campaign57_jointloss.md) prices independent joint records at one and two losses and gives formulas at arbitrary multiplicity.

## When only one tuple is available

[Keep a single tuple](fiftyseven/tupleturns.py) unchanged and grant every setting and every date. With positive mark there are 3,779 different response tables as the tuple and the order vary. Even the best table leaves **two** orders, and 94 tables leave all 120. With no mark there are 7,036 tables and 186 leave all orders. If the underlying numeric tuple is given to the analyst, 308 of the 5,760 have no permutation symmetry but 98 have full symmetry. These are deterministic ambiguities, with no sampling approximation.

Apply the earlier doubling relation $2k_i=b_{i-1}+d_i+j_i-b_i$ where $k_i$ is the original carry, $j_i$ the carry after doubling each phase modulo one, $b_i$ the leading bit of the accumulated residue and $d_i$ that of the step. The two boundary bits are zero. On all 691,200 six-step inputs, each digit word has its positive shortcut representative in $[1,64]$ verified by the accumulated affine numerator. The minimum worst list sizes using zero through five preselected internal boundary bits are $32,16,8,4,2,1$ with doubled carries and $13,8,5,3,2,1$ with both streams. The two old five-step lists agree exactly with [LVI](campaign56_crossingdate.md#a-reverse-test-using-binary-digits). On the particular comparison ending the third step with 15, 912 marked tuples have different third floors and **360** of those have the same shortcut representative. The leading word alone is insufficient even for this short continuation.

Finally put the actual six lists of residues in each [18-pin circuit](campaign56_eighteenpins.md#the-equality-classification) on a seven-clock and use its signed weights modulo seven. For each subset let $s$ be its integer sum. Test the floor $\lfloor s/7\rfloor$, the half-turn bit $\lfloor2(s\bmod7)/7\rfloor$ and floor parity. Every observation on fewer than three positions pairs to zero because it is a linear combination of unary and pair indicators. In the offset-five pattern respectively 9, 17 and 9 of the twenty triples are detected. In both representatives of the offset-one pattern the counts are 16, 14 and 16. The full floor pairs to one in all three cases. Its parity pairs to one only in the first. All 720 orders were replayed on each support. This is a modular signed test, separate from the positive polygon populations. It locates an effect missed by the final parity projection even on a minimal carry support.
