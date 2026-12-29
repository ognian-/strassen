# LVII · Seven names saved when the second centre arrives

[Question](fiftyseven/aheadsplit.md) · [Immediate decoding](campaign55_turnboard.md) · [LVI asymptotic separation](campaign56_ahead.md)

On the 92-destination induced board two independent letters cost exactly **1,437** if the first answer is due at the first centre. With the next centre available **1,430 suffice**. This is a finite gain at the first possible word length and first nonzero preview. It holds for a single encoder that never sees the centres. The price for an increasing two-jump path on the 625-site spiral remains a separate [704-name problem](campaign56_stepshift.md).

Two distinct letters conflict when both can be seen from some strictly earlier centre. Use indices within `joint_sites` of the [LV board](fiftyfive/_turnboard.json). A class of pairs can carry one name exactly when each two different words have different, nonconflicting letters in at least one coordinate. The receiver intersects a named class with the Cartesian product of the two supplied lists. A legal received message leaves exactly one answer.

## A split with a sharp limit

The single-letter board $H$ has dual weights of sum 189 with independent allowance five. An ordinary partition has 38 names. A list of 189 independent sets covers every letter five times. Thus the exact price for giving every letter $m$ distinct names is
$$
 b_{38}(m)=38m-\lfloor m/5\rfloor.
$$
The dual gives the ceiling and fivefold copies plus ordinary partitions attain it. The immediate rule has to give each first letter at least 38 names, because its possible second letters span $H$. This gives the lower bound $b_{38}(38)=1437$ and the same allocation attains it.

Find $t$ disjoint classes $F_i$ in the ordinary partition, each of which appears five times in the fivefold allocation. Let $F$ be their union and $Y$ the remaining alphabet. All sets in the fivefold allocation have weight five by equality. After removing the indicated classes, $Y$ has weight $189-5t$ and exact price $b_{38-t}(m)$. On $F$ the price is $tm$. The two parts may now be read in different orders selected by the message range.

* On $H\times F$ give each first letter $t$ names indexed by the second letter's ordinary class. Use $b_{38}(t)$ names.
* On $H\times Y$ first recover the **second** letter. Give it 38 names indexed by the ordinary class of the first letter. Use $b_{38-t}(38)$ names.

The sum is $1437-\lfloor t/5\rfloor$. With the old witnesses there were 17 eligible classes, giving 1,434. To change the witnesses I enumerated all 1,246 independent sets of weight five, including possible zero-weight members. I assigned integral multiplicities from zero to five with demand five at each site and rewarded columns used five times. An interrupted optimization found 31 such columns. A separate exact cover on the remaining 23 letters supplies their seven ordinary names. The [full witness](fiftyseven/aheadsplit.py) suffices without an optimality claim about the optimization. Its two price parts are **1,172 and 259**.

No choice of these partitions reaches 1,430 by this rule. To do so would require at least 35 removable classes. Return any surplus classes to the remainder. The resulting weight-14 remainder has a fivefold allocation with 14 names, so cannot contain a triangle. Its positive-weight vertices would still have weight 14. The [enumeration](../artifacts/campaign57/aheadsplit.json) on the 78 positive vertices finds no triangle-free subset of weight 12, 13 or 14. It extends an increasing list by $v$ and excludes only common neighbours of $v$ and an already chosen neighbour, stopping above weight 14. The weight cap already suffices for the contradiction. A weight-11 example is $\{1,5,17,39,65,80,83\}$.

With an extra suffix index of multiplicity $m$ the construction costs
$$
 b_{38}(tm)+b_{38-t}(b_{38}(m)).
$$
Relative to two immediate steps, $t=30$ saves $6(m\bmod 5)$, optimal for $0\le t\le31$. The only 25 residues suffice to check this since adding 25 translates all costs by $189^2$. The first two letters and their suffix index are recovered together at centre two.

## Beating the split on the same board

Keep the 31-class partition. Refine both coordinates, giving four rectangles. The $F\times F$ part uses $31^2=961$. Each mixed part uses $b_7(31)=211$ by decoding the $Y$ letter first. The usual one-order construction on $Y^2$ would use 48. A [joint table](fiftyseven/aheadjoint.py) uses **47**.

Here is how the table was obtained and how to verify it. If the open neighbourhood of $a$ lies in that of $b$, replace $a$ by $b$ for the encoder. Then $a,b$ cannot be adjacent, and every edge maps to an edge. In two coordinates, a confusable distinct pair still maps to a confusable distinct pair. This omission of a letter therefore preserves the required separation. Apply four successive replacements on the current induced graph,
$$
69\mapsto58,\quad 57\mapsto46,\quad 58\mapsto47,\quad 5\mapsto22.
$$
On the resulting $19^2$ graph I removed a colour, kept a partial proper colouring and tried assignments by evicting their conflicting neighbours with temporary prohibitions on returning. The archived table has 19 rows of 19 colours. The checker verifies the graph maps, lifts the table, and checks every pair within each name on the original labels. The [independent test](../test_composition57_ahead.py) checks all products of actual centre lists directly. Together the four parts use $961+211+211+47=1430$ on $4761+1587+1587+529=8464$ words.

In 36 of the 47 names neither answer can be given before both centres. Name 1383 contains $(1,28),(7,84),(65,9)$. The first two conflict in their distinct first coordinates. The first and third conflict in their distinct second coordinates. Thus even a per-name choice of decoding order cannot implement this table with a single initial centre.

There is a second distinction. **Every name in this improved table has product weight at most 25.** On $Y^2$ the [observed masses](../artifacts/campaign57/aheadjoint.json) are 33 at 25, eleven at 24, two at 23 and one at 21. Their total deficit from saturation is 19. Each mixed panel loses five. The total deficit 29 is exactly $1430\cdot25-189^2$. Within this mass cap the counting floor is 1,429, and within the residual square it is 47. The latter is sharp for this restriction. LVI's class of weight 26 shows why this floor need not hold for arbitrary joint codes.

I tried 46 on the reduced square and 61 after returning each of nine sampled classes to the residual (so the outer group would have 30). These partial-colouring trials left two unassigned words on the first instance and one to three on the others. They give no impossibility certificate. Finally placing the new code on the last two letters and paying the exact immediate recurrence backwards improves every length at least two. Three letters, for example, cost at most 54,054 against 54,319. Strict asymptotic improvement requires an additional argument such as [the signed trade](campaign56_ahead.md).
