# LIX · Four pair totals determine the price of hiding a fault

[Forecasts](fiftynine/together.md#four-totals-before-eight-addresses) · [Hardware](campaign59_weights.md) · [Earlier interval](campaign59_hidden.md#one-shot-vector-inversion-with-no-damage-message) · [Four pairs](fiftynine/tappairs.py) · [Enumeration](fiftynine/_tappairs.cpp) · [Witnesses and counts](../artifacts/campaign59/tappairs.json) · [Two losses](../artifacts/campaign59/tapread.json)

**The least installed weight for one reading of any of the 371 vectors with an unreported failed address is 148.** With the address reported the price was 54. Keeping the future option to choose any calendar on the two knot histories costs just 15 with the fault hidden. So the value of disclosing the address changes from 94 installed taps to four when the receiver needs only the complete distance schedule. For a single vector require the exact name even if a different fault would have produced the same scalar. Include the intact law.

These are all solutions at 148 up to multiplication of the eight addresses by a unit. The order is $1,7,11,13,17,19,23,29$.

| Weights | Number of marked installations | Distinct readings on 3,339 inputs |
|---|---:|---:|
| $1,11,1,7,69,25,5,29$ | 8 | 2,528 |
| $1,27,3,7,63,5,31,11$ | 8 | 2,619 |
| $1,16,5,7,84,3,23,9$ | 8 | 2,619 |

The first result from sampling cost 309. There was no decrease among all 105,181 changes to one or two of its weights at smaller total, with every coordinate positive. A fresh search gave 296. These are exploratory upper bounds. The table comes from the complete enumeration below. Each final representative was checked again by multiplication in the [actual real cyclotomic basis](fiftynine/blind.py). The scalar need not reveal the law.

## What the population itself tells us to measure

Start with the four pairs at Hamming distance two. Each forces both weights positive, even with full disclosure. Put the addresses in the four groups
\[
             (1,11),\ (7,17),\ (13,23),\ (19,29).
\]
The following two facts give a substantial saving in a complete search. They come from different restrictions of the observation table.

1. For a proposed tie of two weights, add their **five-dimensional exponent vectors** in each row, keeping the other columns unchanged. Do this after each allowed law. A repeated row across different names is now a collision for *every* such weight. Among the 28 choices only the four displayed pairs avoid this immediate obstruction. Imposing any two of the four also gives a collision. The archive gives original names and faults witnessing all forced failures.
2. On the $R$ axis alone there are 25 names. They include zero and the four multiples $\pm v,\pm 2v$ of each row of
\[
  \begin{pmatrix}
  -1&-1&-1&-1\\-1&-1&1&0\\-1&1&0&1\\
  -1&1&1&-1\\-1&0&-1&1\\0&-1&1&1
  \end{pmatrix}.
\]
Here each column is copied to **both** addresses of its group. The [exponent identities](campaign59_weights.md#a-faithful-integer-representation-for-comparisons) prove these readings have exactly their indicated equality relation.

Let $T_i=a_i+b_i$ be the four pair totals. The unpunctured reading is $u=vT$. A hole on group $i$ changes it to $u-v_i a_i$ or $u-v_i b_i$. Thus with $T$ fixed, all splits on **one group at a time** can be tested against the intact replies. Then test the four lists together. Mark a positive magnitude by the row and its sign, and twice its magnitude separately for the doubled name. Opposite readings already occur by negation. A zero is fatal and a repeated positive magnitude is permitted only with the identical signed name. This is equivalent to all nine laws at once on all 25 names.

The first feasible total for this restriction alone is 64. One split in the original address order is $(1,6,1,3,6,3,41,3)$. It ties three pairs, hence cannot work for the whole population. The missing signs of the other generators are consequential even though they never enter the $R$ test.

## Returning to the original coordinates

The unit action permutes the four groups transitively. Put the smallest total first, retaining all options on equality. List unordered splits of each total. After the joint axis test, reject the formal tie obstructions above. The unit 11 interchanges both entries on all four pairs simultaneously. Orient the first unequal pair with the smaller value first, allowing both orientations on every later unequal pair. Among transforms preserving the smallest first total keep a lexicographic minimum. This last step is compatible with ordering the first unequal pair because the lower indices of the pairs are in increasing order and no earlier pair can break its tie. Every orbit contributes. None of the first three reductions uses a guessed order of the four totals after the first.

| Test through total 148 | Surviving cases |
|---|---:|
| Pair totals, first smallest | 4,476,816 |
| Intact axis names distinct | 3,373,816 |
| Some possible split in each group separately | 1,278,735 |
| Jointly valid four-split choices, before tie exclusions | 326,366 |
| Oriented choices after tie exclusions and first swap | 138,172 |
| Full comparisons after all unit checks | 132,420 |
| Successful representatives | 3 |

The last comparison uses all 371 rows and one dictionary across the nine laws, rejecting only different names at an equal scalar. A packed exponent uses powers of 4097, since each component of a difference has magnitude at most $4\cdot148$ and $592\sum_{j=0}^4 4097^j<2^{63}$. Equal hash locations are checked by integer equality. The three solutions are at the very last total. The [earlier two-half test](campaign59_hidden.md#one-shot-vector-inversion-with-no-damage-message) searched only through 72, with a different lower bound and no reliance on equalities along this one axis.


## Keep the schedule and let two inputs fail

A failed reading can hide the name of the vector forever, even with full diagnosis. Puncture the two addresses on which one of the four distance-two pairs differs. Their products agree for **every** installation. This obstruction also survives multiple products on the surviving coordinates.

The [return test](fiftynine/tapread.py) checks all 28 two-hole choices on each of the three 148 solutions above. On the first solution, 18 choices preserve the entire vector population and 26 preserve every schedule with announced holes. On the second and third the respective counts are $(17,26)$ and $(17,27)$. In the one-hole experiment all three permit nine different laws at one particular observed scalar. The decoded vector is unique there. A correct vector reading need never diagnose a fault.

To decide whether a **single bit before installation** suffices, include the intact law and all single losses. There are 37 laws in [this order](fiftynine/diagnosis.py), starting at zero. Select one of the 24 minimum installations for unreported single losses. For each installation put an edge, possibly a loop, between two laws when some pair of opposing histories at those laws loses distance on a schedule. The [six-mask test](campaign59_hidden.md) checks both orders. All laws compatible with a received message must form an independent set in the selected graph. It suffices that they do. This is a joint choice of hardware and a valid block of the decision.

Each of the 24 graphs has a loop. Among 300 unordered pairs of graphs allowing repeats, exactly 240 permit a partition of the laws into two valid blocks. [Use the first solution](../artifacts/campaign59/diagnosis.json) except at laws 12, 23, 29 and 32. There use its translate by 7. The actual hole need never be disclosed afterwards. The [independent test](../test_composition59_tappairs.py) checks all ordered pairs inside the two blocks against every one of the 7,200 normalized pairs of histories. If the bit arrives only after committing to one installation, a loop remains.

## Releasing the naming requirement altogether

**One fixed product preserving every schedule under up to two undisclosed input losses costs 37. With every weight positive it costs 57.** The controlling weights found in the direct search are respectively
\[
 (0,9,2,2,1,3,20,0),\qquad (1,3,6,2,12,30,1,2).
\]
Here the entire calendar, including skipped dates, remains the client's choice. Each opposing history may have a different fixed damage law. The scalar alone serves both. This reduces the first complete price of 175 from an exploratory random search. That sample was $23,5,30,33,31,13,22,18$.

The [eight types of agreement dates](campaign59_gaps.md#the-exact-number-of-deletions) have the following property. Any collection whose common intersection is empty contains a **disjoint pair**. One can check all 256 subfamilies. There are 17 disjoint pairs of distinct types. To lose distance on any schedule the agreements must have empty intersection in this table. Therefore two actual dates always witness the failure. This permits testing the whole set of damage laws at once.

For each eligible pair of dates, group all products at both dates for the 30 normalized left histories and each of the 37 laws. Compare each of the 240 right histories at every law with this dictionary. A coincident key means failure. Keeping any one left representative of the key suffices. The two simultaneous equalities are homogeneous linear equations in the eight weights, since products have faithful exponent coordinates. They also reject later weights satisfying both equations. The [native search](fiftynine/_twogaps.cpp) returns each learned constraint by the dates, two history indices and two damage indices. Dot products use the packing base 1025. A coefficient difference is bounded by $4\cdot57$ at these bills, well below a full radix step, and intermediate sums fit signed 64 bits. Dictionary hashing selects buckets and keys are compared exactly.

Enumerate by increasing total and put a smallest weight first. Keep a weak lexicographic minimum under units. This is legitimate because all possible hole pairs occur and the histories absorb the unit shift. The recursion tries all splits with the remaining coordinates at least that first weight. The [replay](fiftynine/twogaps.py) records [every bill and the exclusions](../artifacts/campaign59/twogaps.json). At the final total the first success suffices. No optimum multiplicity is asserted.

## What changes if the diagnosis itself is damaged?

The [six-message reduction](campaign59_sixmessages.md) solves the noisy decision for the 24 prequalified 148-tap installations. With one false bit and two erasures four bits suffice there. For the sixteen five-bin stocks, the [same error budget](campaign59_sendstock.md) requires five. The price difference comes from which sets of clients can jointly refuse all available actions.
