# Four lies and a switch after the fourteenth reply

[Movement](campaign60_movement.md) · [Calibration model](campaign60_movement_phase.md#keeping-the-original-four-braids) · [Forecasts](sixty/movement.md) · [Checks](../test_composition60_movement_clashes.py)

The marked 13 experiment has an exact late decision. With **four lies and two hidden changes of gain**, every fixed list of fifteen fails. Fourteen fixed probes followed by **one bit choosing the last setting** succeed. Written directions, gains, errors and disclosures are as in [the main study](campaign60_movement_phase.md). The common multiplier may be the initial one or change independently on the two competing explanations.

## Fixed lists

[Search](sixty/movement_clashes.py) · [Load and prefixes](../artifacts/campaign60/movement_clashes.json) · [LIX criterion](campaign59_jacobi.md#a-deletion-criterion-and-exact-prices-beyond-the-five-settings)

Let $t=2e+r$ and $D=2s+t+2$. For a fixed schedule two different braids $i,j$ can give the same reports if and only if deleting $t$ positions leaves at most $2s$ changes of the ratio $Q_i/Q_j$. On jointly truthful positions that ratio determines the relative gain. Conversely realize the changes by alternating which gain moves, then split the deleted sites into $r$ erasures and $e$ lies per history.

### A constant gain at every error budget

Let $L(k)$ be the largest size of a multiset of settings for which no single ratio on any pair occurs more than $k$ times. Then

$$
 L(k)=7k-2[k\text{ odd}].
$$

For braids zero and one the equal-ratio pairs form the perfect matching

$$
 (0,5),(1,6),(2,9),(3,13),(4,10),(7,8),(11,12).
$$

Thus even $k$ permits at most $7k$. Let $k=2h+1$. The settings of multiplicity above $h$ must be ratio-distinct on every pair. At most five exist, by the complete-set check of LIX repeated on all five- and six-subsets. In the perfect matching each additional excess above $h+1$ at such a setting costs at least that much deficit below $h$ at its partner. Hence at most $14h+5$ positions are possible. All ratio classes on all six pairs have size at most two. Take $\lfloor k/2\rfloor$ copies of all fourteen and, for odd $k$, one extra of $0,1,2,4,11$.

The minimum fixed length at $s=0$ is therefore $t+1+k$ for the least $k$ with $6k-2[k\text{ odd}]\ge t+1$. Indeed the allowed load on a list of length $N$ is exactly $N-t-1$. Any unused positions may be dropped from the load construction. This gives a two-place loss on every odd load, even at arbitrarily large budgets.

### First interval where two clashes matter

For $8\le t\le11$ the complete fixed answer is

| Parameters | Minimum |
|---|---:|
| $s=0$ | $D+1$ |
| $s=1$, $t=8$ | $D+1$ |
| All other $s\ge1$ | $D+2$ |

At length $D+1$ the survivors number $2s+3$. To prevent success one needs two equal adjacencies for some rival pair. For $s\ge1$, this is equivalent to finding two equal-endpoint ratio intervals, ordered, allowed to share just an endpoint, with **total interior length at most $t$**. Delete their interiors and spend any spare deletions away from the at most four designated endpoints. Conversely the adjacencies themselves give the intervals. At length $D$ even one equal adjacency suffices. Every six positions have a clash, so this rules out $D$ here. Cycling the complete five works at $D+2$ since three repeats would cost at least twelve deletions.

At $s=1,t=8$ take
$$
 0,1,2,4,11,7,13,6,9,3,8,0,1.
$$
On every rival pair each of its 1,287 five-subsequences has at least three changes. The counts with exactly three are respectively $194,260,177,149,110,187$.

Two finite failures prove the rest. On length fifteen with eight deletions, and length fourteen with nine, no schedule avoids the two intervals. These prefix obstructions persist under extension and larger deletion allowances, since the total number of survivors is still at least four. The respective searches visit 36,075 and 4,933 prefixes, trying all fourteen settings including repeats at every retained node. For each pair and each prefix keep its least equal-endpoint interior length, initialized to infinity. When a color repeats at $i$, let $u$ be its last occurrence. The new interval has cost $i-u-1$. Add the stored minimum **through** $u$ to test whether a second clash is already affordable. Earlier copies cannot give a cheaper second clash nor permit a shorter first one. Also reject if at least $m+1$ positions from $i$ through the eventual end remain, counting $i$, and $i-u-1+m-1\le t$, where $m$ is the number of colors on this pair. There must be a repeated color in those $m+1$ positions. This proves both exclusions.

## A bit at the last possible moment

[All ambiguous prefixes](sixty/movement_fifteen.py) · [Counts and witnesses](../artifacts/campaign60/movement_fifteen.json) · [Independent integer recurrence](../test_composition60_movement_clashes.py)

Set $s=2,e=4,r=0$. The adaptive lower bound is fifteen by [the two failed first orders](campaign60_movement_phase.md#why-the-fourth-lie-is-different). Ask these fourteen fixed directions

$$
 W=(0,1,4,2,11,7,13,6,9,3,8,0,1,4).
$$

**Would direction 2 leave any possible answer ambiguous?** If so use 9. Direction 10 works too. Otherwise use 2. A zero reply on the unchanged braids is necessarily an error, so replace zero by one before testing and decoding. Normalize nonzero histories by dividing by their first reply. This does not affect the gain budget.

Here is a short way to exhaust all failures of $W,2$. On two explanations of the fifteen answers let $h$ count double lies. At least $7+h$ answers are jointly truthful. Between consecutive joint truths discard intervals with a switch or with a double lie. This leaves at least two stationary intervals with equal ratio at both ends. The interiors consist entirely of single lies. Listing **all** ordered interval pairs with total interior size at most eight on the word $W,2$ leaves six possibilities, indexing positions from zero.

| Braid pair | First interval | Last interval | Total cost |
|---|---|---|---:|
| 0,3 | 1–6 or 2–7 | 9–14 | 8 |
| 0,3 | 4–8 | 9–14 | 7 |
| 1,2 | 0–5, 1–6 or 4–9 | 10–14 | 7 |

Consequently no double lie is affordable. There cannot be a third stationary interval, since every two affordable intervals already involve the final position. This forces exactly seven joint truths, four changes on four different intervals and eight single lies. A switch on a nonchanging ratio would require a second switch there to preserve that ratio. Thus exactly four of the six consecutive ratios change.

Enumerate the seven joint positions. There are six choices on the first pair and twelve on the second. Choose which two ratio changes to charge to the first braid and the actual switch dates between the adjacent joint truths. Fix the two gains at the first joint truth by normalizing its answer to one. Each later change is then uniquely determined by the unchanged rival and the next joint position. This gives 54 and 132 paths. Assign four of the remaining eight positions to each side, trying all 70 assignments. Normalize each resulting prefix by its own first answer. Of 13,020 histories there are 8,816 distinct prefixes.

Check every prefix independently against the four full candidate lists. With last gain $g$ and expenditure caps $s,e$, a truth uses the same gain or spends a change from any earlier gain. A lie uses either predecessor with one less lie allowed. A spare switch or lie allows any final answer. Otherwise test the actual possible terminal gains on each candidate. The tests recompute the minimum lie count per gain by a separate recurrence. For final settings 0 through 13 the numbers of still ambiguous prefixes, among these 8,816, are

$$
 932,2388,8816,2712,5238,56,1686,688,6186,0,0,26,3796,2388.
$$

This proves the rule. In particular 2 paired with 11 fails despite those two settings belonging to the complete five. The ledger contains an actual prefix for every nonzero count. Choosing an action needs two options, hence one bit, after the fourteenth normalized reading. This does not count the memory used to compute that bit.

With $r$ erasures repeat the erased request. An erasure-first lower test restores the same surcharge. Thus for **four lies the adaptive minimum is $D+1$ at zero, one and two hidden changes**, with $r$ unrestricted.

**Feedback must begin by probe fifteen for every $s≥2$ at depth $D+1$.** Erase the first $r$ requests in the lower test. Every fixed fifteen-prefix already has the two affordable intervals. After eight deletions the seven survivors have at most four ratio changes. A common transcript can realize these using at most two switches on each side. Now append $2(s-2)$ replies, alternating which gain moves so that the two histories still agree. This works even if every remaining probe is adaptive. At two changes our construction therefore uses its bit at the latest possible moment. The earlier attempts at a stationary priority controller with unbounded changes reached resource ceilings. The last section settles three changes too. The general upper price beyond three changes remains $D+2$.

The next transfer takes the terminal choice to [price disclosure](campaign60_movement_cohort.md). Reject a default setting only on histories admitting two conflicting labels after it, then ask for a single alternative that works on this much smaller population. In reverse, at three changes test a disclosure at probe fifteen by recording the intersection of feasible last **three** probes on each dangerous prefix.

## The next switch needs a second decision on this prefix

[Continuation verifier](sixty/movement_seventeen.py) · [Prefix counts](../artifacts/campaign60/movement_seventeen_pool.json) · [The last bit](../artifacts/campaign60/movement_seventeen_last.json) · [Literal reply replay](../test_composition60_movement_seventeen.py)

**With three hidden changes and four lies the exact adaptive price is seventeen, against eighteen fixed.** Use the very same fourteen-prefix $W$. Every choice can still wait through the fourteenth reply. This time one cannot always commit to the entire tail at that point. On this prefix **36** normalized reply histories each defeat every possible fixed triple. They admit a common probe 2 followed by a bit between two fixed pairs of probes. The count 36 is specific to $W$. The final argument tests all possible openings.

Test $W,11,2,0$ as the default. Any two equal-ratio intervals in order with combined interior size at most eight have combined size at least six. There are 29 of these pairs. No three such intervals in order have total interior size at most eight. Every equal-ratio interval has at least two interior positions. All three conditions are checked directly on the six ratio words.

To see why this is enough, suppose a pair can explain all seventeen reports. There are at least $9+h$ joint truths with $h$ double lies. At most six successive intervals contain switches. Discard these and at most $h$ more containing double lies. At least two stationary intervals remain. Three are impossible. Thus every bound must be tight, with all eight lies used, each switch on a different interval and each double lie on a separate interval without switches. If $h\ge1$, the two surviving intervals already cost six single lies and the double consumes all remaining credit. But its interval has equal endpoints, so needs at least two positions inside. This is impossible. The nine joint truths therefore have six changes of ratio, three paid on either side. As at fifteen, enumerate the actual intervening switch dates and all 70 assignments of the other eight positions. There are 120 choices of joint positions, 6,300 paths, 441,000 histories and **138,160** distinct normalized prefixes through date fourteen.

For each prefix test the following fixed tails in order, taking the first one safe for every reply. Choose the default if the prefix is outside that entire population.

| Continuation | Prefixes still unresolved after this choice |
|---|---:|
| 11,2,0 | 138,160 |
| 13,9,8 | 19,206 |
| 7,11,2 | 5,758 |
| 6,3,9 | 1,440 |
| 6,9,13 | 1,194 |
| 2,11,7 | 1,036 |
| 2,11,3 | 38 |
| 2,2,11 | 36 |

The test keeps the gain possibilities of each actual history at each remaining expenditure. For a rival pair at the end of the prefix with gains $g,h$ let $v=h/g$. After verifying both individual expenditure caps let $s',e'$ be their *combined* remaining changes and lies. The fixed tail is ambiguous for these histories exactly when one can delete at most $e'$ settings, prepend $v$ to the retained ratio list and see at most $s'$ changes. To realize the list, allocate each change to a side with credit and adjust only that gain. On each deleted setting pay an available lie by giving the other side's answer. The converse follows by retaining just the joint truths. No pooling is permitted until after actual prefix feasibility has been checked.

Only $s'+e'≤2$ has to be retained on $W$. Otherwise at most eleven switches plus lies have been spent between the two histories. Of the consecutive joint intervals at least two are stationary without a double lie, contradictory on this prefix. On $W,2$ three such intervals would be required, also impossible. The verifier checks the boundary $s'+e'=3$ directly. Larger reserves could always be reduced to it in this bookkeeping.

On each of the 36 named residuals **all 2,744 triples** are ambiguous. Ask 2. At the resulting 432 normalized histories test $0,1$ and $3,4$. Each fails on 72 histories and the failure sets are disjoint. The ledger records precisely when to select the second pair. An independent check retains all twelve gains and minimizes lies by label through the first and second answers. It verifies all possible final responses. Zero reports are still replaced by one and erasures still repeated.

The fixed list and single decision at fifteen from the previous section supplied the new fourteen-prefix. Here the second decision saves even the 36 prefixes impossible to repair by an arbitrary one-time choice of remaining triple. Choosing $W$ is part of this construction. At the next number of switches, try paying only for a third decision on those branches that force it. The lower argument below tests whether a second decision can be avoided by changing the opening.

### Delaying the first decision forces a second

[All eight openings](sixty/movement_latest.py) · [Gain witnesses](../artifacts/campaign60/movement_latest.json) · [Independent replay](../test_composition60_movement_seventeen.py)

**The second decision is unavoidable for every optimal seventeen-probe policy that waits through fourteen fixed questions.** The first adaptive probe must be number fifteen and on some branch the controller must adapt again at sixteen or seventeen. This concerns the *dates* at which the readings inform the choices. It does not assert a minimum number of possible settings at date fifteen.

Indeed a fourteen-prefix with two equal adjacencies after eight deletions would allow an ambiguous prefix using at most three changes in all, shared as evenly as possible. The three changes left across the two braids can absorb arbitrary adaptive requests to depth seventeen. Reopen the two-interval search with horizon fourteen, removing the longer search's lookahead guard for date fifteen. There are exactly eight possible openings through fourteen, including $W$, after 82,183 prefix visits counting the eight leaves. This is a necessary test. Some survivors may themselves be unusable.

For each of these eight openings the gain ledger supplies **one common reply history** on two rival braids that blocks every fixed three-probe continuation. Its structure is simple. Take pair 0,1 or pair 2,3 as indicated in the ledger. Its fourteen directions give just seven possible ratio values. The last five probes of the opening have five distinct ratios. Each of these five can be the relative gain at the end of the witnessed history with two lies in reserve. Each is also possible on that same history with one switch and one lie in reserve.

To verify the claim, start from zero lies on each gain. For each probe $p$ and reply $y$, replace the cost $L_{s,g}$ at switch cap $s$ and gain $g$ by

$$
 [gQ_i(p)\ne y]+\min\left(L_{s,g},\min_h L_{s-1,h}\right),
$$

omitting the second term for $s=0$. Do this separately for both braids, checking each cap of three switches and four lies before comparing their combined reserves. The test replays the witnesses independently with *exact* switch counts as well.

Whatever three probes the controller now announces, if any ratio lies among the five, use that relative gain and pay lies on the other two. If none does, two of the three have the same ratio since only two values remain. Pay one lie on the third probe and one change to take the repeated value. Thus the whole triple cannot be chosen from the opening replies alone.

The proof even applies to **any** attempted depth $D+1$ at $e=4$ and $s≥3$ after initial erasures. Use these same three-change budgets first. Any further $2(s-3)$ probes can be absorbed by the additional changes, alternating sides as before. If the opening itself had two affordable intervals the prefix argument already covers the whole remainder. The unresolved case is how many further decisions and how many total readings suffice at four changes and beyond.
