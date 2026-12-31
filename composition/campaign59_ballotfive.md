# Five writes and a bound on changing a comparison

[Forecast](fiftynine/gainsieve.md) · [Experiment](fiftynine/ballotfive.py) · [Tables](../artifacts/campaign59/ballotfive.json) · [Checks](../test_composition59_ballotfive.py)

## A hidden short-name pairing that changes a real bill

Use the [previous ballot calendar](campaign58_choices.md#one-mark-and-an-adjacency-bit-per-triple). Keep two fourfold names at their actual positions. Permit every other name to be a pair or triple. Buy two writes at one eligible date, one at an adjacent eligible date and up to two further single writes at distinct eligible dates. The table covers at most four writes to any one name since at most three of its dates are eligible. The [physical library](fiftyfour/_equal.py) adds the previously unused $1110$ fourfold price of 1,389.

**The LVIII marks still determine each adjacent pair's best savings over the two orders.** They also determine every optimal date and the price. But if the order has been committed, they no longer suffice. On ten long-date supports the 105 outside words per support yield 42 cells with different bills under at least one committed order.

The first witness is
\[
 021203120413041,\qquad 021302120413041 .
\]
Hold dates three and four, numbering from one. With two writes on date four the savings are **2,209 and 2,010**. The first schedule can spend one of the extra writes on the first occurrence of the triple containing date four. Its marginal is 601 rather than the available long second marginal 402. Both schedules yield **3,675** after switching the doubled date to three.

### Why optimizing hides this difference

Write $L_i$ for the $i$th eligible date of a long name. The old marks specify eligibility, the first date of every triple, and whether its next physical position is the same name. The prices below come from the [single-name table](../artifacts/campaign56/firstfour.json).

* When both adjacent dates are outside, the adjacency test supplies their within-name interaction. Two untouched long first dates save $2\cdot614$. Any one remaining short marginal is at most 601 and an untouched pair of single short writes on the same name gives just 592. Nor can two single writes to one untouched long name beat the two firsts. The short matching cannot intervene.
* With only long names touched, unused short slots have the public single prices 402 and 190. Even when the two supplements fall on the same untouched triple their combined price $592=402+190$ is unchanged.
* With one long and one outside date, a doubled **long** leaves at most 402 as the value of the remaining opening on the singleton-touched short name. If the long date was $L_1$, its own next single already adds $2195-1228=967$, and the untouched long first adds 614. Otherwise the two available first dates add at least 614 each individually. Thus the missing pairing never matters.
* A doubled **short** date facing a long single on $L_2$ or $L_3$ leaves both 614 first marginals available. The only possible use of a hidden partner is therefore opposite $L_1$. Its largest two extras are bounded above by $614+601$, since two extra singles on the touched long add only $1389-614=775$. Even starting with the largest short double, the total is at most $804+614+614+601=2633$. The competing order already saves at least $3485+190=3675$ by completing the touched long name.

Thus for **all** ordered prices one can additionally flag each ordinary outside opening next to a long first date as a middle of a triple or a pair opening. At most four positions need this test regardless of the total live names. **Four additional bits are necessary in the worst case** if the extra message must be purchased before learning which committed order will be queried.

Take long names $A,B$, four triples $H_1,\ldots,H_4$ and four pairs $P_1,\ldots,P_4$. Independently set $(X_i,Y_i)$ to either $(H_i,P_i)$ or its reversal. Write $H,P,Y$ for the four-name lists in order. The physical word is
\[
              H\ X_1 A X_2 X_3 B X_4\ Y\ H\ P\ (A B)^3.
\]
The four triple marks are the initial four dates. All four adjacency bits vanish and the eligibility pattern is fixed. Ask for the bill when $X_i$ is doubled and its neighboring long date single. It is 2,209 precisely for $X_i=H_i$, otherwise 2,010. Thus all sixteen answer vectors differ. The [direct check](../test_composition59_ballotfive.py) prices every choice of two further writes on all sixteen calendars. If only one such query is specified in advance, a single bit suffices and the earlier pair of calendars forces it.

If this distinction must be learned after committing the order, it cannot restore the option to exchange orders. Conversely, when the order is free the original ballot graph and its edges remain valid without the extra payment. This is a useful reverse test for any proposed sufficiency claim formulated on prices alone. Freeze one stage of the optimizing policy and ask for the same observations again.

## Two free questions at each end still leave a real obstruction

Use the [width-two exposed header and previous replacement trees](campaign58_choices.md#how-much-of-the-old-interrogation-can-stay). Quote depth plus payload before adding the common header tariff. Write $T=9,10$ for the truthful interrogation limits imposed by a bill of 16 on shapes $(4,2,2),(3,3,2)$. Keep every installed label at its original binary answer address, with the following permissions. On **both** shapes 16 still fails even in each of these relaxations.

1. Choose any adaptive first **two** questions. From answer depth two through depth $T-3$ retain the old questions, allowing arbitrary choices at the final two levels.
2. Permit one freely located replacement per truthful path anywhere before the final two levels, also both final levels free.

Exempt the remaining suffix entirely at any old premature leaf, permit immediate common decisions at every step and dispense with **all** deadlines once honesty is impossible. A rejection therefore also rejects the original service under the respective editing constraint. A replaced label still goes left for a negative and right for a positive. The theorem concerns editing at the same answer addresses.

For the first test it suffices to follow the two negative replies. They have a truthful witness for every choice, including repeats. For 28 possible questions this gives 406 unordered multisets. A permutation of those questions leaves their all-negative population unchanged. The archive retains the joint sizes of the live and honest sets. All 406 continuations fail on each shape. For the second test, at each address try retaining the old comparison and, when permitted, every replacement with the edit now spent. Both answers must pass, with edit availability inherited separately below a retained question. This permits edits chosen after seeing any earlier answers.

The state is $(X,U)$, with $U$ still honest. For answer side $Y$ recurse on $((X\cap Y)\cup U,U\cap Y)$. At the final two levels test every question recursively against the original whole acceptance sets. At a last question, if $U$ lacks a common action then every answer retaining honesty must fail, since it still retains all of $U$. The implemented bounds use exactly these tests and leave all successful [older witnesses](../artifacts/campaign58/choicesprefix.json) intact.

This supplies a necessary redistribution of changes across a path. A winning tree at 16 must change a middle question somewhere even when both endpoint windows are free. Some truthful prefix must require at least two changed questions before its last two levels unless the old premature leaf exemption was already reached. It does **not** preclude a fully fresh bill of 16.

## Research omissions and constraints

### Policy restrictions

None affected these pricing questions.

### Interrupted investigations

The earlier interrupted unrestricted trials remain outside the deadline evidence.

### Mathematical obstacles

The unrestricted 16–17 interval on both shapes remains open. The next test is a common state cut allowing a second freely placed edit, with actual spent deadlines on surviving continuations. The sharp four-bit supplement applies to the whole ordered price table. It leaves the optimal compression of the underlying eligibility and pinned endpoint data open.

### Technical limitations

The finite five-write controls retain the ten long supports. The general mark theorem uses the actual physical savings table and two long names.

### Scope deviations

The fresh prefix test allows arbitrary comparisons at both ends but retains prescribed middle labels. It does not certify a claim about all adaptive interiors.
