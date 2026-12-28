# Campaign LVI · Buying pole and length comparisons with spare digits

[Original comparison](campaign55_polechoice.md) · [Prediction](fiftysix/decision_protocol.md) · [Driver](fiftysix/poleprices.py) · [Exact trees](fiftysix/_polepanels.cpp) · [Results](../artifacts/campaign56/poleprices.json) · [Independent tiny trees](../test_composition56_poleprices.py)

Use the [original normalization](campaign54_polebits.md) and 38 registers on all 12,376 sorted sextuples drawn with replacement from 1 through 12. Each register reports binary digits **in order** after subtracting its public minimum and scaling by the least power of two strictly larger than its spread. Dyadic tails end in zeros. Even an implied digit costs a reading to advance the register. Compare the first $d$ digits as integers, with answer one for a **strict** inequality. The two questions are $S_{2,2}>H_{12}$ and $H_2>S_{2,2}$. Equality gives zero in both directions. A direct reading of both displays costs $2d$ with a public policy. A sender who already knows the sextuple can name its rank in 14 bits or just announce the answer in one.

**The extra digit changes the optimal policy for uniform lists while leaving the first question unchanged.** Even six available reads leave the original first-question boundary exactly where it was for every prior and installation price. This refutes the prediction. Changing the requested comparison to three digits does move that boundary. In the reverse direction, one visible erased digit raises an all-depth optimum from three to seven.

## What is purchased

The tree is shared in advance, so no additional address is sent during ordinary use. A node costs a branch flag and a six-bit register number. A leaf costs two bits including the answer. Save the tree in preorder with the zero subtree first. Let $n,m$ count lists with answer zero and one and $x,y$ be the corresponding sums of depths. Give answer one probability $t$, with $0<t<1$, uniform within each class. The installed policy price $z$ is charged over $N$ uses, giving the objective
\[
  (1-t)x/n+t y/m+z/N.
\]
Audit prepaid trees ($1/N=0$), 20 uses and 100 uses. Correctness is required everywhere. The uniform-list prior is $m/(n+m)$, different from equal answer weights. Also test both ends of a width $10^{-18}$ enclosure of the [LV hidden-side decision](campaign55_twin.md). Carrying a prior across studies is an experimental intervention. It requires no identification of derivative direction with the answer.

## All paid choices through six visits

The full-support minima use the following programs, listed from cheapest storage upwards within each question. The $H_{12}$ and $S_{1,0}$ displays are interchangeable at the root where both appear. Multiplicity counts different installed programs including register labels. The cap column is the first allowed worst-case depth in the sweep where this choice is feasible. A single register needs at least 17, 17 and 18 readings respectively in the three families.

| Family and classes $(n,m)$ | Plan | Cap | First visit | $x$ | $y$ | $z$ | Multiplicity |
|---|---|---:|---|---:|---:|---:|---:|
| $A$ two digits, pole larger $(12312,64)$ | $A_0$ | 4 | $H_{12}$ or $S_{1,0}$ | 40262 | 152 | 38 | 2 |
| | $A_1$ | 4 | $S_{2,2}$ | 31292 | 152 | 47 | 4 |
| | $A_2$ | 5 | $S_{2,2}$ | 26876 | 164 | 56 | 4 |
| | $A_3$ | 6 | $S_{2,2}$ | 26868 | 176 | 65 | 4 |
| $B$ three digits, pole larger $(12246,130)$ | $B_0$ | 6 | $H_{12}$ or $S_{1,0}$ | 43790 | 540 | 65 | 4 |
| | $B_1$ | 6 | $S_{2,2}$ | 34818 | 542 | 74 | 8 |
| | $B_2$ | 6 | $S_{2,2}$ | 32108 | 566 | 101 | 16 |
| $C$ two digits, $H_2$ larger $(22,12354)$ | $C_0$ | 4 | $S_{2,2}$ | 72 | 25396 | 47 | 1 |
| | $C_1$ | 4 | $H_2$ | 62 | 25419 | 56 | 2 |

Five readings are impossible for $B$ even with adaptation. Its best uniform-list expected depth is $32674/12376$. The two original four-bit problems retain the [smaller cap exclusions](campaign55_polechoice.md) from LV. For $A$ a fifth permitted reading lowers the expected optimum from $31444/12376$ to $27040/12376$. The sixth can only reduce the sum of depths on the negative class by another eight, at the price of twelve more on the positive class.

Here is a rule for **every** $N$, extending the frozen audits. For each successive upgrade let $(a,b,c)$ record the saving on the zero class and the extra costs on the one class and storage. Use the rows
\[
\begin{array}{c|l}
A & (8970,0,9),\quad (4416,12,9),\quad (8,12,9)\\
B & (8972,2,9),\quad (2710,24,27)\\
C & (10,23,9).
\end{array}
\]
Start at subscript zero. Advance through feasible upgrades while
\[
 \frac{(1-t)a/n-t b/m}{c}>1/N.
\]
Keep both choices on equality. In each family the successive left sides decrease strictly for every $0<t<1$, by comparison at zero and one. Thus no skipped purchase can improve the bill and no later offer changes the first-question threshold. Each wall has the sum of the adjacent multiplicities. In particular $A_3$ can win only for $N>13851$ and $t<16/4633$. The count of first labels at a tie is the size of the union.

With prepaid storage $A$ changes its winner at $16/4633$ and $2944/4483$ but always starts with the pole. $B$ changes at $6775/12427$ and $22430/22901$, switching the root at the latter. $C$ switches at $61770/62023$ just as in LV. The old derivative prior $0.582045681756572534\ldots$ selects the following policies. Both ends of the interval agree.

| Prior source, six visits available | Prepaid | 20 uses | 100 uses |
|---|---|---|---|
| Derivative side | $A_2,B_1,C_1$ | $A_0,B_0,C_0$ | $A_1,B_1,C_1$ |
| Fair classes | $A_2,B_2,C_1$ | $A_0,B_0,C_0$ | $A_1,B_1,C_1$ |
| Uniform lists | $A_2,B_2,C_0$ | $A_1,B_1,C_0$ | $A_2,B_1,C_0$ |

Under uniform lists the first batch sizes strictly beating the public $2d$ rule are 31, 24 and 25 respectively. This includes the cost of the tree. At 20 uses every fitted choice in the uniform row still loses to simply reading the two displays. In reverse, [holding the visibility threshold fixed](campaign56_foxhold.md#the-physical-tests) on the first derivative while changing the other side can reverse whether the guarantee changes before that threshold. The prior alone gives no such ordering.

## An all-depth control

The three-digit comparison $H_2>S_{2,2}$ has just **one** negative list, six ones. Its optimal tree is unique at **every** cap at least three, with every interior prior and any nonnegative storage price. Read $H_2$ three times on the all-zero path, stopping on the first one. No two-bit tree decides it.

Indeed let $k$ count entries larger than one. The ordinary display is $k/8$. The pole display is $\sum u^2\log^2(u)/8192$ with natural logarithms. Each nonzero summand before scaling is at most $144\log^2(12)<1024$. Thus the three-digit pole integer is strictly less than $k$ for every $k>0$.

Every register after normalization is additive with nonnegative contributions, zero at one and each strictly below $1/6$. No first bit detects a list with $k\le3$, and no pair of next-digit questions detects one with $k\le1$. These unavoidable zeros lie on the negative list's path. Reading $H_2$ exhausts the two lower bounds and then isolates the negative. It takes three reads on the negative and
\[
  12375+\left(\binom{14}{3}-1\right)+11=12749
\]
on all positives together. Here the number with $k\le3$ is the number of sorted triples from 12 values, padded by three ones. Three nodes cost 29 bits. Every other correct reduced tree has depth sums and storage at least these.

For equality the first bit must detect even four twos with two ones. For $H_j$, $j\ge3$, the four unit contributions on that list total at most $4/16$. For each pole label the contribution at two is at most $1/11$ of the maximum at twelve, by the power and logarithm formulas. Hence only $H_2$ works. Its second digit is forced by the list with two twos and its third by a single two. A query on a new register could detect neither. This proves uniqueness under full support, including after any increase in allowed depth.

## Why all tied prices are covered

Recompute the original 52 certified digits, exposing only the first six to the tree search. For every mixed state try the next digit of any register and recurse on both answer branches. The lengths of all purchased prefixes and their outcomes determine the surviving lists regardless of the order of queries to different registers. The memo key retains the order within a register. At a pure state stop, using a canonical zero on an empty branch. These are counts of reduced programs, excluding arbitrary dead code. Drop a triple if another is weakly cheaper on every coordinate and strictly cheaper on at least one depth sum. Every dropped offer is strictly worse for all interior priors, at any allowed batch size. Keep different storage costs with the same depth sums since they tie if installation is free. At identical triples combine counts and first visits and keep the first word in lexicographic order. Counts multiply over the two subtrees and add between different programs. At the last digit, intersect the masks of all registers separating the two classes, testing both orientations. Applying this same rule under each possible next purchase handles two remaining digits.

There is a useful necessary test **even for adaptive programs**. A path taken by a particular list must purchase one differing digit against every opposite answer. For a fixed opponent, store the first differing position at each register. To enumerate sufficient prefix purchases for a subset of opponents, choose an uncovered opponent and branch on every register, extending that prefix just far enough. Every successful path contains one of the recorded allocations by induction. At a state subtract the paid prefixes coordinatewise, clipping deficits at zero. If all allocations still cost more than the remaining depth, that list rules out the entire state. If every possible allocation exhausts the remaining depth, the next address must contribute to some remaining deficit. Intersect these necessary tests across any surviving lists.

For speed the code uses up to 192 opponents near each minority list by weighted disagreement on the first three digits. Discard a list's **whole filter** after 384 recursive visits or more than 80 recorded allocations, and apply at most four complete filters at any state. These choices weaken pruning only. A complete recursion without filters on small synthetic instances independently checks the triples, multiplicities and first visits. At each full root the driver intersects a price line against every other line and includes ties even when a line wins at just one prior. The archive records counts, all first visits, prices, the three prior sweeps and one canonical word per triple. It verifies every winning representative against every list.

## A visible lost digit

Test a single failed reading with the register already advanced, at every internal node of each verified representative. Require the original bit before resuming the same tree. If that bit is already constant on the surviving lists, resume immediately. Otherwise one further purchase recovers it exactly when the available next bit is equal or complementary on **all** the surviving lists. This is necessary because a nonconstant binary response determined by one bit must be a bijection of that bit. It is sufficient by substitution. The next bit of the advanced register also qualifies. Cache the additional answer and reuse it when the original program next requests that position. The total number of reads increases by at most one, possibly breaching the original cap.

With a public recovery rule no address is transmitted. An explicit replacement instruction costs six address bits plus one orientation bit and the new read. Where retry of the original position is independently allowed, it costs a single additional read if that address is known. The latter requires stronger hardware. The archive gives each attempted position in preorder with list count and either null for an implied bit or the full menu of valid replacements. An empty menu rules out immediate single-query simulation. A redesigned suffix might still decide without learning the erased bit.

For each canonical representative the number of failed positions with empty menus is three in $A$, five in $B$ and four in $C$. These are positions in the installed tree, including visits on different paths. The first reading of $A_0,B_0$ admits immediate replay on the twin display, whereas a lost first pole reading admits no one-step simulation. Even two programs tied on the first-question boundary can therefore have different initial recovery guarantees. No optimization over the recovery properties of all tied words is claimed.

### A sharp erased decision, even with arbitrary redesign

For the unique three-digit $H_2$ tree **every** failed read needs exactly four further purchases in the worst case, even if only the answer is wanted. A fixed continuation buys the next four digits of the fresh $H_3$. Its normalization is 16. Any nonzero contribution is at least $1/16$, so the decision is immediate from the resulting integer. A public fallback thus gives worst-case cost seven. If the fallback has to be named, six bits specify $H_3$ once with four repeats understood.

For necessity take the all-ones history at a visible loss of digit $i$ of $H_2$. On all lists containing only ones and twos the contribution per two on any fresh register is at most $1/16$. To distinguish a single two, either buy four further digits or finish $H_2$ through digit three, at cost $3-i$ when $i<3$. The list with $2^{3-i}$ twos has just the erased bit set on $H_2$, with all earlier and later bits zero. It needs at least $i+1$ digits of a fresh register. Both obligations hold along the same negative path. This proves the bound for every $i$.

Even a complete redesign against one visible erasure cannot lower the cap below seven. Follow the negative path and mark the first reading that would distinguish the list with a single two. Lose precisely this reading. Within six visits no pole register can help on that pair. For $S_{1,0}$ the contribution is $1/128$. For $S_{1,1}$ it is $2\log 2/256$. For higher orders the contribution at two is at most $1/36$ of the maximum at twelve, hence below $1/216$ after normalization. Each $H_j$ distinguishes the pair by just one digit, with position at least three, and position three possible only at $H_2$. Two distinct such digits require at least $3+4$ purchases. The erased reading cannot supply its own replacement. The upper construction pays this cap while preserving the original optimum on every clean record.

## Verification limits

The large search used one single-threaded pass. Host overheating curtailed a second pass. The independent small-tree enumeration, the two full four-digit controls from LV, the exact price and tie checks and the all-list replays of winning representatives completed. They do not give a second independent exclusion of all better six-visit policies. The driver requires a C++20 compiler and GMP with its C++ bindings. Run `python -B -m composition.campaign56 poleprices` and `python -B -m unittest test_composition56_poleprices`.
