# Five bits with protection, six with exposed questions alone

[Predictions](fiftysix/decision_plan.md) · [Decision model](campaign55_booleans.md) · [Policies and bounds](fiftysix/firstballs.py) · [Replays](../artifacts/campaign56/firstballs.json) · [Independent split checks](../test_composition56_firstballs.py)

The prediction that parity would remain optimal through six bits fails **at both five and six**. The first strict improvement is five when ordinary replies are cheaper than protected ones. With ordinary questions alone the first strict improvement is six. With cheaper or equal protection the [LV answer](campaign55_booleans.md) stays seven.

Questions are Boolean functions chosen from the past replies. A protected answer costs $p$, an ordinary one $u$, and at most one ordinary reply may be flipped or flagged. Wrong bits cost one, abstention costs $c$, a terminal private coin is legal, and stopping with unknown bits incurs a single $s$. Write $a=\min(c,1/2)$. In each positive example $p=a=1/2,s=0$ unless stated. A flagged symbol is replaced by zero. The [parity price](campaign54_paths.md) already allows arbitrary adaptive questions of that type, both channels and the same terminal decisions.

| Bits | Ordinary fee | Parity optimum | Boolean optimum | Policy |
|---:|---:|---:|---:|---|
| 5 | $5/16$ | $5/2$ | $39/16$ | Mixed |
| 6 | $1/4$ | $5/2$ | $9/4$ | Ordinary only |
| 6 | $1/3$ | $3$ | $17/6$ | Mixed |

## The five-bit policy

Identify five-bit words with integers from 0 to 31. Write $B_i$ for the Hamming ball of radius one about $i$. Make a single ordinary query distinguishing
$$
 A=B_0\cup B_7\cup\{10,13,18,21\},
 \qquad
 A'=B_{25}\cup B_{30}\cup\{11,12,19,20\}.
$$
These disjoint sets of size 16 cover the cube. Conditional on the reply the indicated side is clean. Every input on the other side is possible with its error spent.

Ask a **protected** question testing membership in the two balls on the indicated side. On success one more protected answer identifies the ball. Output its centre. Otherwise four clean words and sixteen spent ones remain.

Use the new pair of balls $(B_{26},B_{29})$ on the first reply $A$ and $(B_3,B_4)$ on $A'$. In each case the two disjoint balls contain all four clean words, two per ball, with the remaining four entries of each drawn from the spent side. This precise incidence is needed. Split the eight unplaced spent words into two groups of four in numerical order and attach each group to one ball. Ask ordinarily which of the two groups with its ball is present. Then test membership in the indicated ball with another ordinary question.

* On success the word lies in that ball. A lie on this final test could only come from a clean word with the preceding reply truthful. That word was already in the ball.
* On failure all survivors have spent their error. They lie among the four original clean words and the four unplaced words attached to this reply. Three ordinary index bits suffice.

The bills are at most $2p+u+1,p+3u+1,p+6u$, respectively for the first ball, later ball and exact decision. This policy beats even the exact parity price in a neighborhood of the displayed fees by continuity.

## Six bits, ordinary only

Take the eight words whose occupied positions, numbered 1 to 6, have exclusive-or zero. Their balls are disjoint by minimum distance three and leave eight words. Put one leftover in each block, matching both lists in increasing order. Send the three-bit block index ordinarily. At every receipt there are eight clean words and precisely 24 spent candidates in the three neighboring blocks. Call the indicated seven-word ball $B$ and its leftover $v$.

Ask whether the word lies in $B$ or among the first eight spent candidates in numerical order.

* **Yes.** Ask if it lies in $B$. Two positive answers imply membership, as in the five-bit test. Output the centre. On a negative second answer the only survivors lie among $B,v$ and the eight indicated candidates. All are spent. Send their four-bit index.
* **No.** Only $v$ remains clean. The spent candidates are $B$ and the other sixteen entries. Use five ordinary questions. Give $v$ the all-zero label and the 23 spent entries distinct labels of weight at least two. There are 26 available. Weight zero or one means $v$, and every other attainable reply gives its exact label.

The cost is $\max(5u+1,9u)$. Substituting in the parity formula shows strict improvement exactly for $1/5<u<3/10$ with the other stated prices. In particular these six-bit questions replace a [23-bit construction](campaign55_booleans.md) for the existence and first-length problem. The latter still works in its own price interval.

**A second mixed policy.** Use the same blocks. First query the half of the block index ordinarily. Ask with protection whether the word lies in the four balls of the indicated half. If so two more protected answers identify its ball. Otherwise four clean words and 32 spent remain. Assign the clean words six-bit labels $0,7,25,30$ and reserve their disjoint balls. Give the 32 spent words unique labels among the remaining 36. Send the six bits ordinarily. The maximum is $\max(3p+u+1,p+7u)$.

## Optimality and the first lengths

Use the [LV clean and spent population bound](campaign55_booleans.md#a-bound-for-every-adaptive-tree-through-four-bits) with diameter capacities from the same proof. At cost strictly below $V$ a leaf reached after $i$ protected and $j$ ordinary questions with two words at distance $d$ requires
$$
 ip+ju+da+s<V .
$$
A uniform prior on the two words proves the loss bound. A singleton only requires $ip+ju<V$. At each leaf allow the maximum size at the permitted diameter. Through six bits the needed caps for diameters $0,1,2,3,4,5$ are $1,2,n+1,2n,1+n+\binom n2,32$ for diameters below $n$. Keep the maximum number of spent survivors for each possible clean count. A protected split adds child allowances. An ordinary split of clean counts into $x,y$ must reserve $y,x$ spent places in the two respective children before adding their remaining allowances. Reject any negative allowance. This relaxes every actual strategy. The verifier recomputes each row and the tests check boundary populations by trying every clean split and locating the largest feasible spent assignment by bisection. No population capacity is taken as proof of geometric feasibility.

At five with the displayed fees the strict cap allows only 30 initial clean words. Through four [LV](campaign55_booleans.md) excluded any gain, proving the first mixed length. At six the same calculation even proves the following complete ordinary price curve for $p\ge1/2,a=1/2,s=0$ with protection unavailable to the Boolean strategy,
$$
 \min(10u,\max(5u+1,9u),3).
$$
Here the outer choices are ordinary exact correction and immediate guessing. With protection available, for $0\le u\le1/3$ the exact price becomes
$$
 \min(10u,\max(5u+1,9u),u+5/2)
$$
when $p=1/2$. For the lower bound on each affine segment take the larger endpoint bound on permissible diameter separately at each $(i,j)$, enforcing strict inequality. Over $[1/5,1/4],[1/4,5/16],[5/16,1/3]$ the caps give maximum clean populations 58, 58 and 58. Thus no strict gain over the matching policy on each segment is possible. At $1/3$ with protection forbidden the cost-three strict cap gives 48. Monotonicity then supplies the ordinary lower bound three above $1/3$. For the ordinary segment $[1/4,1/3]$, the greatest strict radius permitted by $9u$ occurs at $1/3$. Below $1/5$ divide the cost by $u$ and use monotonicity of the remaining prices as $u$ decreases, with zero handled separately.

**Why ordinary queries on five input bits cannot improve parity at any fees.** Assume five input bits, with ordinary questions only, and normalize $u=1$ by rescaling all losses. A strict improvement on the parity price $V$ must have $V\le9$. Put $w=V-s$. For ambiguous leaves $j+da<w\le 5a$. If $a=0$ ambiguity is excluded. For $V\le8$ we have $w\le8$, giving $d<5-5j/8$ and leaf caps
$$
 (16,16,10,10,6,2,2,1).
$$
If $V>8$, both parity disagreement prices at $b=3$ are eight, forcing the agreement prices to be at least $V$. Thus $w\le\min(9,5a,4+2a,6+a)$. For $j\le4$, maximize $(w-j)/a$ using $5a$ and $4+2a$, giving at most $5-3j/4$. For $j=5$ the bound $4+2a$ suffices for $d<2$. For $j\ge6$ use $6+a$. The resulting caps are
$$
 (16,16,10,6,2,2,1,1,1).
$$
The ordinary split recursion allows at most 26 and 28 clean inputs respectively. If $u=0$ parity already costs zero. Thus six is the first ordinary improvement.

The full mixed-price surface at five and six is open. The key distinction for [inspection](campaign55_inspectionword.md) and [bank service](campaign55_latebank.md) is the placement of spent candidates relative to the clean ones. In the five-bit script the same true word needs a different neighborhood test after a changed receipt. Storing only population sizes cannot certify that test.
