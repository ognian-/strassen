# A late exception on the 000 board

[Study](campaign61_rightsets.md) · [Prediction](sixtyone/rightsets.md) · [Calculation](sixtyone/rightsets_allowance.py) · [Every prescription and certificate](../artifacts/campaign61/rightsets_allowance.json) · [Checks](../test_composition61_rightsets_matrix.py)

**One named client can invalidate every one of the 240 previous minimal guarantees, by a suitable choice of population.** For the fixed seven-type population that previously forced the bit, the cheapest change instead takes 7,737 clients. Exempting one entire tuple type suffices there. The distinction between support and multiplicity reverses the recommended test.

## Timing and population

Keep [frame 27 of 000](campaign60_rightsets_matrix.md#which-partial-populations-force-the-fifth-leg), both column conventions, all fixed marginals on 51,768 clients, the after-three bit, full after-five disclosure and the old final split. At 2,645,120 the earlier bound forces split index two and zero excess on every client. Keep these conditions, including the same common prefix. Permit the sender to flag an exception externally at the bit, allowing that client its own zero-excess suffix. The flag and its name are extra service. The ordinary bit must differ from the fifth leg on the **nonexempt** population, up to complementation. This rules out changing a bit solely on a client who never uses it. We price the permitted exceptions separately from the original objective.

Index a tuple by $8r+4j+2k+f$ as in LX. Prescribing a set $P$ requires at least one client at each named tuple. Every other mass is free subject to the original marginals. Compare the minimum sets $P$ forcing the fifth leg on **every** completion.

| Extra service | Fewest prescribed types | All inclusion-minimal prescriptions by size |
|:---|---:|:---|
| None |2|6 of size 2, 138 of size 3, 96 of size 4|
| One physical client |5|915 of size 5, 888 of size 6, 936 of size 7, 36 of size 8|
| Every client at one tuple |6|1,231 of size 6, 5,954 of size 7, 27,126 of size 8, 7,214 of size 9, 1,788 of size 10, 82 of size 11|

For one client the example $\{0,1,4,12,13\}$ works. For one type add 5. The first example fails under the latter rule. Masks 0 and 1 can then serve the ordinary population, with 8,057 clients on type 4 sent separately. The [archive](../artifacts/campaign61/rightsets_allowance.json) gives the integer population.

## A case where deleting one element is exact

At every eligible prefix of either convention the same eight maximal zero-excess masks survive. Denote them by $M_i$ in the [original order](campaign60_rightsets_matrix.md). Pair 2,3 gives the disjoint fifth split. Every rival can be enlarged to some other pair of maximal masks. Enlarging both to the same mask introduces no missing case since it is contained in a pair. The old eight competing unions $U$ admit populations positive throughout $U$ and nowhere else, with an alternative partition.

The projected capacities still exclude every other undominated pair after removing one client. Each falls short by more than one except pair 4,6, which wholly misses the $j=0$ marginal of 25,048. For every $t$ outside each old $U$, subtract one occurrence of $t$ from the required marginals. The calculation exhibits a positive completion on **every type of $U$** in all 74 tests. Thus a prescription forces the bit despite one exempt client exactly when it hits each old complement in at least two distinct tuples. Equivalently every one-element deletion must contain some old minimal prescription. The [witness selector](campaign61_rightsets_clients.md) suggested that deletion criterion. Restoring the marginals was essential to justify its converse.

## Where the deletion criterion breaks

Allow exempting all clients of one type. There are twelve additional undominated-by-the-old-list pairs to examine, after excluding 2,3. Their 132 possible single-type enlargements admit **86 exact positive fillings** and 46 strict impossibilities. For each admitted pair $i,j$ and outsider $t$ there is an alternative partition on all of $M_i\cup M_j$. Hence these enlargements must also enter the list that a robust prescription escapes. The old criterion using only eight unions misses the payment by a large exceptional type.

Here is a reusable test for the fixed marginals. For any proposed support let $A_r$ be the set of its binary corners $(j,k,f)$ at level $r$. Let $R_r$ be its required mass and $v$ the three required totals of ones. For each of the [earlier cube normals](campaign60_rightsets_matrix.md#seven-types-are-necessary-regardless-of-which-question-works) compute

$$
D_n=\sum_r R_r\max_{x\in A_r} n\cdot x - n\cdot v.
$$

A negative value excludes every population on that support, even allowing zero counts on some columns. The archive gives such a normal for every rejection. For positive witnesses first reserve one unit in every column. Assigning an additional unit at $x\in A_r$ uses $\max_{y\in A_r}n\cdot y-n\cdot x$ from slack $D_n$. Try a column with a large permitted integer increment, then backtrack if the remaining requirements cannot be met. Every success is verified by summing the final columns. The proof needs no assumption that all nonnegative slacks ensure integrality or that this choice of increments is universal.

To reproduce the minima, take the complements of all admitted supports. Adjoin a new complement at a time. Every old minimal prescription meeting it remains minimal. To one that misses it add a single element of the complement. This preserves minimality precisely if every old element keeps a private complement, meaning an earlier complement still met only by that element. Intersect the earlier private complements for an element to find all additions that would destroy its necessity. This keeps the enumeration small enough to record all 43,395 minima of the last rule.

## Fixed populations

The two [seven-type controls](campaign60_rightsets_matrix.md) retain their exact counts. The first admits a different split without any exception. For the second, covering all currently admitted tuples with a pair of masks while discarding the least total outside them gives **7,737**. Pair 1,6 omits types 12 and 14 of sizes 2,632 and 5,105. Minimizing the number of omitted types instead gives **one**, witnessed by pair 0,5 omitting type 21 of size 9,059. Each competing restriction is checked to differ from the fifth partition or to admit an overlap enabling a change. The two fixed populations and all 240 old minima are exercised separately.

This returns a concrete qualification to the witness selector. A quota on the combined population can require fresh feasibility certificates for the clients left after an exception. The next comparison would give the six active witness games prescribed attendance totals, allowing a single external client versus a whole active-pair class.
