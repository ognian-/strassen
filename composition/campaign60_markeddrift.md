# Buying twelve positions or seven decisions

[Clock and precision contract](campaign60_marked.md) · [Drift thresholds](sixty/markeddrift.py) · [Archive](../artifacts/campaign60/markeddrift.json) · [Adaptive game](sixty/markedguide.py) · [Policies and counterexamples](../artifacts/campaign60/markedguide.json)

Give each physical location on the twelve-cycle its own hidden integer height in $[M,2M]$. Each height persists on revisits. On every edge, including the closing edge, the ratio of the two heights in **either** order is at most $\kappa\ge1$. The known cap is the same in both hypotheses. No parity or sign of the individual detuning is disclosed. Observe only the ordinary cubic, to independent error at most $c\lambda_M$ per query with $\lambda_M=(2M)^{-3}$. Success means exact identification for some $c>0$ uniformly at sufficiently large $M$, against every permitted error. No cost is assigned to moving between positions in this experiment.

**Theorem.** With unknown travel sign there is a threshold $\kappa_*$ strictly between 1.187719261 and 1.187719262. For

\[
                    1.17\le\kappa<\kappa_*
\]

either word recognition or full identification of the 144 oriented phases costs exactly **twelve fixed reports or seven adaptive reports**. At and above $\kappa_*$ no number suffices. For $1\le\kappa<1.17$ the seven-report rule continues to work, sometimes with many reports to spare. The lower endpoint 1.17 is sufficient for our adversary. We do not claim it marks a transition.

## A three-choice equation on a cycle

Ignore pairs with unequal nominal readings at a selected position. The finite nominal alphabet can be read correctly for large $M$. For a tied pair let $u_i,v_i$ be the two nonzero derivatives at the $i$th selected position, arranged in physical cyclic order. Write $\Delta_i$ for the number of edges from there to the next selected position. Set
\[
  h=\ln(d_1/d_0),\qquad f_i=\ln|u_i/v_i|,\qquad
  y_i=f_i+\eta_i h,\quad \eta_i\in\{-1,0,1\}
\]
using the [two actual tails](campaign60_marked.md#the-measured-walk). For $\kappa>1$ a pair can agree through first order **if and only if** one can choose the $\eta_i$ with
\[
             |y_i|\le\ln8,\qquad |y_{i+1}-y_i|\le6\Delta_i\ln\kappa .
\]

Indeed, the limiting radii $s=(2M/H)^3$ are between 1 and 8, and adjacent log radii differ by at most $3\ln\kappa$. Equality of the two first variations makes $y_i$ the log ratio of the second radius to the first, with $\eta_i$ the difference of the two height parities. Conversely use the two log radii $(\ln8-y_i)/2,(\ln8+y_i)/2$. Interpolate linearly across unmeasured sites. Each chosen parity admits either sign of detuning by specifying the residue modulo four. Thus no independent sign obstruction remains.

These continuous tests control the actual integer experiment. If there is no solution, compactness of the finitely many sets of first variations gives a positive uniform gap. If there is one, contract all log radii toward $(\ln8)/2$ by replacing a fraction $C/M$ of each with the center. For fixed $\kappa>1$ take $C$ sufficiently large. Rounding heights to the required residue moves each log radius by at most $12/M$ for large $M$. The contraction provides slack of at least $C\min((\ln8)/2,3\ln\kappa)/M$ for the boundary and adjacent bounds. The measured discrepancies are $O(M^{-4})$. This works at a binding edge. At $\kappa=1$ all heights in a history are exactly equal and one uses the common-height analysis directly.

The least fatal $\ln\kappa$ for a fixed choice of hypotheses minimizes the largest edge cost $|y_{i+1}-y_i|/(6\Delta_i)$ around the loop. Condition on the first of at most three choices and keep the least maximum cost at each current choice. The [checker](sixty/markeddrift.py) uses intervals to reject inadmissible radii and certify log values within $10^{-12}$. Rounding edge costs up on the same grid gives a total error below $2\cdot10^{-12}$, since taking extrema introduces no additional error. The exponential enclosures certify the following downward truncations. A dash means no failure even at independent heights. Travel is hidden except in the first numerical column.

| Consecutive reports | Word, given travel | Word | Oriented phase |
|---:|---:|---:|---:|
| 2 | 1.030230682 | 1.014198641 | 1.000084794 |
| 3 | 1.030747101 | 1.018850680 | 1.002279336 |
| 4 | 1.072015351 | 1.072015351 | 1.023065707 |
| 5 | 1.092327699 | 1.073481881 | 1.029865835 |
| 6–8 | — | 1.079182677 | 1.079182677 |
| 9–11 | — | 1.082800504 | 1.082800504 |
| 12 | — | 1.187719261 | 1.187719261 |

Among *pairs* of positions, adjacency is best for the word. Full oriented recovery instead tolerates the most drift at offset four, up to a threshold between 1.000791702 and 1.000791703. Opposite positions alone do not observe the travel sign even at a common height. In particular $o(M)$ additive drift costs no leading order with two adjacent reports, despite free changes of parity and sign. This is stronger than preserving a single residue class.

## Four indispensable positions

The entire nominal orbit at the last ordinary clock origin can be written as 24 readings of one circular word, allowing both directions and all starts. Each reading corresponds to two hypotheses. Use W24 going backwards and V34 going forwards as the reference pair. At indices $j=0,\ldots,11$ their common nominal pattern is
\[
                 \text{A B B A B B C C B A A D}.
\]
The four letters correspond to different values and are disjoint from the other origins' nominal alphabets. The latter 96 oriented phases are already distinct in three consecutive nominal readings. The [proof checker](sixty/markedguide.py) verifies this partition on the actual inputs.

For this reference pair use $f_j$ at every position and put
\[
             \kappa_*=\exp((f_6-f_5)/6).
\]
Both $f_5-f_4$ and $f_7-f_6$ strictly exceed $f_6-f_5>0$. Below $\kappa_*$, agreement at **4,5,6,7** would require $\eta_4>\eta_5$ and $\eta_6>\eta_7$. Consequently $\eta_5\le0\le\eta_6$ and the middle edge fails. At $\kappa_*$ the complete admissible choice is
\[
                (-1,0,-1,-1,1,0,0,-1,1,0,-1,-1).
\]
Only the middle edge binds. The resulting two histories at the twelve addresses can always give identical noisy replies, even to a rule adapting to arbitrary previous reports.

It remains to show what it costs to find the four positions. For a course $(i,d)\in\mathbb Z/12\times\{\pm1\}$, physical query $t$ reads index $i+dt$. Its required set $B(i,d)$ consists of the four physical addresses giving indices 4 through 7. A nominal decision tree can identify the course and include all of $B(i,d)$ within seven reports. The [archive](../artifacts/campaign60/markedguide.json) gives the ordered query list for each course, with common choices through every common transcript. Use the resulting four fine reports to break the remaining tie. Reading the other origins takes only three reports as above.

## A lower bound against decisions using every digit

Nominal indistinguishability alone would not prove the lower bound. Construct a *single fictitious fine report at every index*. Give position $j$ its nominal value plus $d_0\lambda_M\exp(T_j)$, where
\[
          100T=(1168,974,974,1168,908,908,572,696,974,1168,1168,1260).
\]
This refines the nominal word to
\[
                       \text{A B B A E E F G B A A D}.
\]
The key is that omitting **any one** of 4,5,6,7 makes this same report stream feasible to within $O(M^{-4})$ for *both* hypotheses. Here are the height parities, read in increasing order with the omitted site removed.

| Omit | W | V |
|---|---|---|
| 4 or 5 | `11111001100` | `10110010110` |
| 6 or 7 | `11111101100` | `10110110110` |

For a retained index with parity $b$ and slope $u$, the required log radius is $T_j-\ln|u|-bh$. The sign is freely selected within that parity. All log radii are strictly between 0 and $\ln8$. Their differences per intervening edge are below $.469<3\ln(1.17)$, including the gap over the omitted vertex. Hence interpolation and rounding apply. The selected omissions can differ between courses.

One fixed missing address already loses after a rotation. For the adaptive lower bound give the observer the *exact letters of the fine word* and ask only to cover $B(i,d)$, even without identifying the course. Let $S$ denote the surviving courses, $T$ the visited addresses. The finite recursion accepts when all $B(i,d)$ for $(i,d)\in S$ are contained in $T$. Reject if any $|B(i,d)\cup T|$ exceeds the budget. Otherwise try each unqueried address, accepting one if every nonempty letter class after that query accepts recursively. The first address can be zero by rotation. The [calculation](sixty/markedguide.py) rejects budget six on the finer alphabet and accepts seven on the nominal one with the stronger requirement of a unique course. Revisiting cannot help against these fixed replies.

For any rule on the original real observations simulate it on the fictitious numbers, which depend only on the fine letters. On a losing course at least one of the four required positions was never queried. The two completions just given for that omission make this entire adaptive transcript valid, with exactly those same numbers as noisy replies, for any fixed positive error coefficient once $M$ is sufficiently large. Thus even a rule using low-order digits or changing with $M$ cannot distinguish the two words. All lower bounds concern worst-case guaranteed success.

This gives a concrete link between the [common-scale test](campaign59_shortbands.md), bounded physical drift and the [whole-family continuation game](campaign60_walkcells.md). The logarithmic constraint first turns two hidden calibrations into a three-choice path. A single compatible family of partial completions then turns arbitrary real decisions back into a finite cover game. A direct return test would charge the steps of the seven-report policy and allow occasional parity disclosures. The budget of twelve fixed versus seven adaptive here counts addresses queried, with movement free.
