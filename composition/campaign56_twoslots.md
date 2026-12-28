# LVI · Recomputing a walk in two registers

[LV six releases and register prices](campaign55_sixpairs.md) · [Scope](campaign56_plan.md)

## Choice before the calculation

Use the 184 fifteen-product presentations on walk 19 through catalogue distance six, counting actual operations at two registers and allowing repeated XORs. Keep each product at multiplicity one, free input sources and the eight dedicated final accumulators. Compare retained sixteen under its own lower bound. I expect at least two extra XORs at two registers. Test by cutting at products requiring two non-unit inputs. Across such a product no previous output combination can survive. If a sum is carried to the next product there is only one free input register, so the possible sharing on one leg can constrain the other two. Check independently with an explicit schedule. Keep the extension of quotient weight filters through seven releases separate from this fixed set of 184 presentations.

## Peak two costs four extra sums

The minimum executed count among the 184 presentations is **45 XORs** at peak two. With three registers [LV](campaign55_sixpairs.md) gives 41. The retained sixteen-product minimum is 35 with two registers. One register is impossible in both families. At a product whose two input masks both have weight at least two, the operands must be simultaneously resident. Every one of the 184 has at least seven such products. Among the 132 original retained lists the counts of these products are

| Count | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lists | 32 | 54 | 31 | 12 | 3 |

The [retained classification](campaign54_release.md) can only append the previously absent bit 16 to a retained first factor. Thus at least three such products remain in every retained sixteen-product program, including any above the best XOR score.

If the product price is $p$ and each live slot costs $h\ge0$, the two lower envelopes are
$$
 15p+2h+\min(41+h,45),\qquad 16p+2h+35.
$$
The fifteen-product side wins precisely at $p>6+\min(h,4)$, with equality giving a tie. Above four the premium stops growing. These are counts of operations and peak storage. They exclude paid copies, spill memory, extra product evaluations, mixed-leg gates and use of the final accumulators for intermediate results. They make no claim about the unreleased part of the full tensor search space.

### An attaining two-register program

Take [LV row 42](../artifacts/campaign55/sixpairs.json), numbered from zero. The [full script](fiftysix/twoslots.py) gives the destination of every gate. Product order is
$$
 7,9,1,8,0,2,4,5,6,11,12,14,13,3,10.
$$
For instance, on the second leg make $18=2\oplus16$, then use it to make 146 and 26 with a product in between. Later use 176 to make 432, overwrite 176, and recover it from 432 by adding 256. After product 12, add 16 to the retained 288. This gives 304. Use the other register to form 432 on the first leg from 304, emit product 14 and keep 304 for product 13. Only the last three products require shared output work.

Write $P_i$ for the scalar from product $i$. Keep $P_{13}$, use $304\oplus256$ for the input to $P_3$, immediately update output mask 18 with $P_3$, then update mask 128 with $P_{13}+P_3$. Retain this sum while making $P_{10}$. Add $P_{10}$ and update mask 73. The identities $128+73=201$ and $18+128+73=219$ involve disjoint bits and verify all three output masks. Total cost is 29 input sums, two internal output sums and 22 updates less eight first writes. The [independent test](../test_composition56_twoslots.py) executes the actual slots on all 262,144 pairs of binary inputs and compares with the original tensor.

## A lower bound allowing arbitrary recomputation

Call a product requiring two non-unit operands a double. Cut at every double. Between consecutive doubles $i,j$ include the output of $i$, the inputs of $j$ and both sides of the products $F$ occurring strictly between them. Zero denotes the missing endpoint on the first and last interval. At $i$ there is no earlier output value still live, and at most one operand can remain after allocating the product's destination. Any preparations before $i$ are therefore lost except for this operand. At $j$ every output from this interval must already have been drained into its own dedicated final accumulators.

For inputs use $I(i,j,F)$, the sum of separate lower bounds for the requested masks on each leg in $F$ and $j$, granting unlimited space and one free starting mask from $i$ on one leg. Minimize over the two choices of leg. For outputs from a group $S$ charge $O(S)$, a lower bound for generating the third-leg masks from unit inputs. The [transposition argument](campaign54_release.md) applies to each group that finishes without leaving a live output register. With one charge per contribution to a final accumulator and each internal sum paid, the actual cost is at least $O(S)+|S|$. Indeed prune unused gates and reverse the edges from the final ports. Each internal sum receives at least one reverse contribution and each original product receives at least one. Summing the reverse additions gives the stated shift. Restore the global adjustment of $15-8=7$ only once. Write $D_x(S)$ and $D_z(S)$ for the direct input and output sums of weights minus one, separately per occurrence.

### Why some paid combinations force loss of all input reuse

Cut the interval again each time **no output register is live at the next product birth**. If every block is a singleton, the charged sum before the shift is bounded below by
$$
 I(i,j,F)+D_z(\{i\}\cup F),
$$
with any dummy product omitted. Otherwise take the first longer block. Its second product is born with a previous output register still live. These two values take both slots. No earlier input survives. The same holds for the third and every later birth in the block. Each input after the second must therefore be formed from scratch. At the end of the block there is also no input from before its last birth. Allow preparations after this birth to belong to the suffix.

* If the block starts with $i$ and also uses $T\subseteq F$, let $u\in T$ be the first after $i$. Charge $I(i,0,\{u\})+D_x(T\setminus\{u\})+O(\{i\}\cup T)$.
* Otherwise let $B$ be the earlier singleton products of $F$, and $T$ the new block, with first two $U\subseteq T$. Charge $I(i,0,B\cup U)+D_z(\{i\}\cup B)+D_x(T\setminus U)+O(T)$.

In both cases add the best interval bound from zero to $j$ on the unspent part of $F$. Minimize over all sets and choices described above. No fixed output schedule is assumed. The suffix decreases in size, giving a well-defined table $C(i,j,F)$. Finally start at zero and minimize
$$
 C(i,j,F)+V(j,H\setminus\{j\},L\setminus F)
$$
over the next double $j$ among those remaining in $H$ and $F\subseteq L$ among the other remaining products. With no remaining doubles charge $C(i,0,L)$. Every actual order gives one of these decompositions. Relaxing local programs can only lower this minimum.

### Small linear lower bounds

For each set of demanded forms remove repeats and sources. Treat a free starting mask as one extra independent coordinate. Every computed form lifts either to itself or to its sum with that mask and the new coordinate. Try both possibilities for every demand. Group source coordinates by connected overlaps of lifted supports. Each component of $q$ coordinates needs at least $q-1$ two-input joins, since a gate can join at most two previously disconnected source sets. Any extra dependencies between components only increase the forest bound. Minimize over lifts.

Also charge each distinct demanded non-source once. Extra values can be searched without recomputations inside this relaxation. Close under available demanded sums and try all possible additional XORs one at a time, retaining everything. The final extra must immediately enable some demand. The [implementation](fiftysix/_twoslots.cpp) uses the [LIV helper search](fiftyfour/_xorcost.hpp) with a free source inserted when needed. It first excludes all helper counts strictly below three unless the forest or an earlier witness already settles the bound. On a failure to find a program it uses the larger of the forest bound and demand count plus three. Thus the helper cutoff is an admissible lower bound for programs of *any* length.

[The 184 rows](../artifacts/campaign56/twoslots.json) give the list number, relaxed input bound, that bound plus the old unrestricted output price, and the interval bound with the output cuts. The separate comparison alone reaches only 42. The first interval pass excludes prices below 45 everywhere except list 59, where it gives 44. Repeating that list with four in place of three gives 45. Six rows still meet the lower bound of 45, including the attaining row. This is a minimum over the family, with no assertion that all six can attain it.

**Connection and reverse test.** At an interruption, a state useful to an updater may be incompatible with a later storage requirement. Here the second overlapping product is a forced loss of every incoming input value. In reverse, allowing the suffix to start with a free input precisely when the cut permits it gives an actual cheap continuation on 304. Granting free space independently to all outputs and inputs would have missed three XORs in the lower bound. The rank tests on a [seventh release](campaign56_sevenlabels.md) face the corresponding requirement that every shared column have the same representative across the whole tuple.
