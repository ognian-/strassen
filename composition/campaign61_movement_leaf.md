# Three comparisons in the full pilot cell

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Guard](sixtyone/movement_guard.py) · [Path counts](../artifacts/campaign61/movement_guard.json) · [Leaf replay](sixtyone/movement_leaf.py) · [Charges](../artifacts/campaign61/movement_leaf.json) · [Checks](../test_composition61_movement_leaf.py)

Within the [4,446,092,851,200 orders agreeing on pilot 1653](campaign60_movement_walk.md) there is an exact local rule. Restore both service totals on the 24 damaged tuples if and only if

$$
   53\prec52,\qquad53\prec65,\qquad53\prec63.
$$

Here $j\prec k$ means that the *name assigned* to physical gate $j$ is smaller than the name assigned to gate $k$. The three comparisons are independent given the pilot constraints. Exactly 555,761,606,400 orders survive, an eighth of that cell. On these 24, equality in the aggregate forces equality for every individual.

## Why the internal trials matter

Start at the forced opening. With external state $M$ find all viable next gates at the winning primary and secondary score, evaluating depth eight on the physical graph. If any gate below 50 wins on names the choice is fixed. Otherwise each possible winner must precede all other viable gates in that tie. Extend the pilot comparisons, take transitive closure and branch only on acyclic choices. Every total order follows precisely one resulting path, and every such path can be realized.

Across the 24 tuples there are **1,368** such outer paths. Replay each complete path with a realizing order, then use [the independent failed-set check](campaign60_movement_walk.md#a-work-certificate-for-all-1358-pilot-paths). In a lookahead failure charge the union of all failed descendant trials, keyed by residual mask, depth and gate. For a success take the union before its first successful child and through that child. At every reached flexible internal choice all mobile candidates succeed and have the same failed set, checked literally. At each flexible outer tie all mobile alternatives at the winning score are viable. The separate opening and ordinary successful chains are charged as in LX. This proves constancy of **work** across each path as well as equality of the deterministic repair result. The failed sets alone cannot select the physical winner.

On tuple 574023 the 18 paths divide into six preserving both services and twelve adding two to each. Every passing path forces the first two comparisons. On 574024 the 36 paths divide evenly, with failures adding one at capacity 15. Every success compatible with the first two forces the third. Conversely on *every* tuple each failure is inconsistent with the three. All observed increments are coordinatewise nonnegative. Compatibility here is tested on the transitive closure of both orders, so a longer comparison cycle is detected as well. Swapping two labels in the old nomination recovers exactly the old ten successes among the 75 attempts consistent with the pilot.

Intersect the passing comparisons jointly over the tuples. After the first, second, fourth and ninth tuples there are 6, 18, 36 and 72 joint paths. The count remains 72. Their linear extension counts sum to the full guarded order count. Yet walk plus repair work has **18 distinct totals**, each on four paths, from 55,114 to 56,034. The guard preserves service while leaving a spread of 920 operations. Its two deterministic extreme representatives were chosen before reopening the other tuples.

## How far does the rule transfer?

Keep the full [four-leaf recognizer](campaign58_movement.md#actual-directed-work-on-all-four-leaves). On each of the 116,820 tuples ask 41 and then 16 or 34 as appropriate. Preserve installations 12, 15, 3 on leaves one, three and four, with no repair on leaf one. On leaf two perform the original walk and positional repair for order 14, all ten screened transpositions and the two frozen extremes. Use the original width-four repair from position 18 at budget 2,048. Charge both operations and 1,000 per unit of reported service at each capacity. The baseline uses 48 per installed order and totals 14,554,010,728 at service vector $(9,189,173,5,135,904)$.

**Nine of the ten transpositions preserve both services on every tuple.** In particular the previously unconfirmed swap $52,66$ cuts walk work from 8,382,291 to 8,373,576 and repair work from 4,082,370 to 4,056,357. Both final service totals on this leaf stay at 450,519 and 244,731. The total bill falls to **14,553,976,000**, a saving of 34,728. This improves the earlier 23,685 by 11,043. The original two successful swaps $51,53$ and $52,53$ retain their savings of 23,439 and 23,685 respectively.

Only $52,62$ fails among the ten. At tuple 857526 the second service first increases from 48 to 49. Among all 5,886 tuples there are 36 such unit increments and six with both services larger by two. This explains the aggregate increase $(12,48)$. Thus the three-comparison test on the 24 damaged tuples cannot certify the whole leaf.

The representative minimizing work on those 24 is also unsafe. At 885876 the old pair $(84,49)$ becomes $(85,50)$. Ninety tuples undergo that increment. The maximum-work representative on the 24 preserves both services everywhere and saves 21,558 overall. These two examples reverse the ranking by pilot work. All service increments in this thirteen-order test are nonnegative in both coordinates, so matching both totals forces individual equality for every menu assembled from these orders.

## Price of a further reading

Try each of the 66 existing readings (slot zero is the no-test control) once on the second leaf. For every nonconstant test and both sides of that test, replay each nominated complete order. Charge 5,886 more questions and 48 for each distinct order now installed on this leaf. Compare two obligations. The first requires the sum at each capacity to equal the old sum. The second requires both equalities on every tuple. A formal lower control chooses the least work on each individual tuple among orders preserving both individual services, with recognition donated and just one installation charged. It bounds only this menu under the individual requirement.

There are 46 nonconstant readings and the same winner under both obligations. Reading 26 tests the second axis at $\{43,44\}$. On the 4,563 negative answers keep $52,66$. On the 1,323 positives use the **minimum-work representative that failed** when used on the entire leaf. It is safe here. Joint work is 12,425,970, another 3,963 operations saved. Charging the extra 48 and 5,886 questions leaves this policy **1,971 more expensive** than fixing $52,66$. No other reading ties it.

For a uniform question cost $u≥0$, keeping the extra setup charge at 48, the threshold is exactly
$$
 u=\frac{3963-48}{5886}=\frac{145}{218}.
$$
Every nonconstant reading pays the same number of questions. Choices of the same order on both sides reduce to the fixed comparison. The displayed reading with two orders is optimal below the threshold and a fixed order is optimal above it. This conclusion covers one extra mandatory reading on this leaf and the thirteen nominated orders. Even a free individually chosen order under the stated oracle accounting costs at least 14,553,961,078, leaving at most 14,922 of further improvement in this menu.

### No deeper adaptive tree can beat the fixed price at unit cost

[Lower certificate](sixtyone/movement_follow.py) · [Every first choice](../artifacts/campaign61/movement_follow.json)

Measure work above the row-by-row free oracle at 12,415,011. The best fixed order spends 14,922 extra. For a live set $S$, write $F(S)$ for the least excess of using one of the thirteen orders on all of $S$. A service failure is forbidden. Entering a further question costs $|S|$, whether or not its eventual reply helps.

Any continuation on $S$ therefore costs at least $L_1(S)=\min(F(S),|S|)$, even giving away individual decisions upon paying for a question. Compute
$$
 L_2(S)=\min\left(F(S), |S|+\min_j [L_1(S_j^-)+L_1(S_j^+)]\right)
$$
over nonconstant questions. Force a first question and add both children's $L_2$ bounds to 5,886. The minimum over all 46 possible first questions is 14,877 at reading 27. The two child contributions are 2,646 and 6,345. This is a lower bound at **any depth**, allowing every future decision after the third question to be free.

An improvement needs at least two different orders installed, because a single-order policy can just skip all the questions. This adds at least 48 over the best fixed setup, giving $14{,}877+48=14{,}925$. The certificate succeeds by **three operations**. Thus the fixed swap is optimal even for unrestricted adaptive timing on this menu. The bound does not certify three as an attained loss, or determine the full tree threshold at a discounted per-question price.

The [reservation comparison](campaign61_movement_transfer.md) also has a cheaper conditional observation than its global counterpart. Try learning a late receipt only on a subleaf where paid changes remain possible. Conversely give the order selector just one early reading on which the membership of all 90 adverse histories can be certified and charge every reading used to find that subleaf.
