# Windows before the failure and prices after a return

[Forecast](fiftynine/spiralrights.md) · [Calculations](fiftynine/spiralrights.py) · [Archive](../artifacts/campaign59/spiralrights.json) · [Tests](../test_composition59_spiralrights.py) · [Context protocol](context/README.md)

## Installing a transient-fault reader

Keep [the same catalogue](campaign56_beforerate.md) of 144 Boolean windows, 16 observations, trusted initial 78, and [the LVIII health model](campaign58_rightsets.md#boolean-windows). Install paid tests by catalogue number. Each attempted question after the first uses a fresh physical support on that path. Two different branches can use different questions on a common support. A silence is declared on the call itself. An inversion arrives as an ordinary bit.

| Damage allowed | Total depth | Minimum installed, including 78 | Subsequent catalogue entries of a minimizing bank |
|---|---:|---:|---|
| One silence | 5 | **9** | 60,131,9,4,127,62,7,100 |
| One inversion | 7 | **11** | 131,61,4,60,8,132,93,7,127,6 |
| One of either type, unknown ahead of time | 7 | **11** | Same ten and 78 |

The optimal depths are the [earlier ones](campaign58_rightsets.md#boolean-windows). The old eight with distinct supports could attain six under silence but fails under inversion even without a deadline. The new **stock** lower bound also rejects every eight-test repair under silence at depth five.

There is no way to precommit to the next test independently of the answer to 78, even at full stock. The first question on each eight-element half must divide it evenly. For silence the adversary can spend the fault later, leaving two ordinary bits after the new reply. For inversion let $j$ remain clean after that reply. The other $8-j$ have already spent the fault. The remaining five tests need $6j+8-j\le32$ distinct transcripts, including one inversion in every possible remaining position on each clean history. Both replies therefore require $j=4$. The balanced lists on the two halves have lengths five and 27 and are disjoint. An early announcement of which half to use is worth the difference between feasibility and failure. On a bank of optimal depth a single carried bit achieves that distinction.

### Weighted obligations

For a pair in the same half, an installed stock must contain at least $d=2$ separating tests for silence and $d=3$ for inversion. Otherwise the adversary can give common replies, silencing the unique difference or charging the two possible differences one to each history, despite adaptivity. Under silence the bank also needs **two** balanced questions per half because the first after 78 could be erased.

The [integer certificate](../artifacts/campaign59/spiralrights.json) gives the following positive weights, total 58, indexed in observation order starting at zero.

~~~text
0,8    2     0,11   2     1,9    1     1,11   3
2,4    2     2,5    2     2,15   4     3,10   6
4,5    1     4,15   5     5,14   4     5,15   1
6,14   6     8,11   6     9,11   1     10,14 12
~~~

Pay six more for balancing the half 50300, given as a bit mask. On every allowed question the sum of weights covered is at most twenty. For inversion $3\cdot58+6=180$ forces at least nine subsequent questions. At nine every positive-weight distance must be exactly three. The three pairs on $2,4,5$ have positive weights but their three distances sum to an even integer on every binary panel. This forces ten. A silent answer can always be filled arbitrarily and charged as the one potential inversion in an inversion tree. The mixed computation uses the explicit silence branch as well.

For silence $2(58+6)=128$ rejects six. At seven, require all 56 pairs and both balance tests to be covered twice, even those with weight zero. Track the sets needing two and one or more additional hits. Choose a remaining requirement with largest remaining demand and then fewest eligible columns. Branch by the earliest available witness of that requirement, excluding earlier witnesses in that branch. When the remaining slots equal a demand every next column must hit it. Start with slack twelve, charging a column twenty less its **useful** weight, dropping already completed obligations. This leaves 61 seven-column stocks before checking the physical paths. The archive retains all of them. For each half the exact clean and spent recurrence tests every legal next question, excluding later use of the same physical support. None serves both halves. The [tests](../test_composition59_spiralrights.py) follow every true history and every allowed fault position on both winning trees.

## How many price intervals can appear?

First use the [LVIII job-start contract](campaign58_observations.md#three-returns-remove-two-price-ranges). The targets $232,233$ have unresolved pairs $\{0,1\},\{1,2\}$ respectively. Keep the outward and return caps $(2,1)$. The quote at $k\ge1$ returns is
\[
             Q=5+f+\min((k+1)p,p+D),\qquad f,D\ge0,\quad p>0.
\]
At zero move charge **four strict advantage intervals are impossible**, including First. Three are attainable already for Busy at [two returns](campaign57_observations.md#three-tariff-intervals-without-an-emergency-clause). For Busy on $233$, $f\ge1,\ k\ge3$ the exact strict set is
\[
              p>\max\{(1+2f)/(k+1),1+2f-D\}.
\]
In particular, raising the first slope beyond four cannot open a new middle component here. On $232$ the tail has $1+f$ in place of $1+2f$. For $f<2$ include the additional interval
\[
   0<p<\min\{(2-f)/(b-k-1),(2-f+D)/(b-1)\},
   \qquad b=5+3t\ (k=3+2t),\quad b=7+3t\ (k=4+2t).
\]
This follows from the one extra viable row $3+bp+2f$. The other nonconstant maximum contains $6+f+(k+1+t)p$, which defeats the first branch of the quote.

### Symbolic recurrence

At each of the twelve reachable states retain the current layout $x$ and arms $U$ already purchased. Take a legal triple $(r,t,z)$ of completed outside service, interrupted layout and returned layout, with Busy $t=r$, and First changing just the nominated job at interruption. A change to 4 costs one start for each changed job. The initial state costs one start if it uses 4. A terminal row costs
\[
  1+2[2\in U]+3[3\in U]+f\,\#\{\text{wrong final slots}\}.
\]
Take the maximum of the immediate stop, completion at $r$, and the returned policy, augmenting $U$ along the actual branch and adding all starts there. Prune a row of a maximum only by coefficient dominance, and a policy only if every row of a cheaper maximum is dominated by some row of that policy. Retain all incomparable policies.

Write $k=3+2t$ or $4+2t$. The [tables](../artifacts/campaign59/spiralrights.json) give complete sufficient policy lists with row $(a,b,c,r)$ denoting $a+(b+rt)p+cf$. Subtract the coefficients at three from those at five on matched rows, and construct a symbolic candidate on all twelve states starting at three. **Two iterations of the recursion in the four nonnegative coordinates** reproduce the same diagrams with every $b$ replaced by $b+r$. This finite equality proves by induction that the lists suffice at every horizon. The six maxima of the earlier three-return computation occur at $t=0$ on $233$.

* On $233$ Busy, every nonconstant policy at $k\ge3$ has either a row beginning with 6, slope at least $k+1$ and mismatch at least one, or a row beginning with 3, slope at least $k+1$ and mismatch three, or a row beginning with 4, slope at least $k+1$ and mismatch three. For $f\ge1$ all fail. On $232$ the rows beginning with 3 and mismatch **two** may have intercept less than $5+f$ when $1\le f<2$. The consequence for this target is considered separately below.
* Below $f=1$ the first kind still fails. On $233$ the surviving nonconstant policies each have every slope at least $k+1$. If they win anywhere they win for all sufficiently small $p$. Their union contributes at most one interval and the constant policy one more. First has at most two policies at each horizon. Every single maximum wins on an interval, by intersecting the strict linear tests against both branches of $Q$.
* For $233$ Busy at two returns the maximum containing $(6,4,2)$ fails, leaving three candidates. At one return the maximum $(6,2,2)$ fails. The policy with $(3,1,3)\vee(6,1,1)$, if viable, wins on a tail, hence joins the constant policy. The other three are $(3,1,3)\vee(3,3,2)$, $(3,2,3)$, and $(4,1,3)\vee(4,2,2)$. At $f<1$ each viable one wins near zero. At $f\ge1$ only the first can win. The $232$ list has at most three policies at **every** horizon.


## A positive cost per changed job reopens an interval

For Busy on $233$ there is a stronger direct classification for every $k\ge3$, $f,w,D\ge0$. Keep the quote above, adding $w$ to the internal price of **every moved job**. Starts still cost $p$. There are at most three strict advantage intervals. Even at $f=1$ the previous half-line may split into two. At positive $w$ three are sharp even at **ten** returns.

A legal returned layout is $abb$ with $a\ne b$. The completed outsider must have distinct last two entries. As only one job can return and an outbound mover cannot return on the same step, exactly one of the repeated slots changes on the outbound branch and the other follows on the return. The outsider has only two arms. The new singleton must be the old $b$, since it must differ from the new repeated value $d$. Thus the round is necessarily
\[
          abb\ \longrightarrow\ bdb\text{ or }bbd
                 \ \longrightarrow\ bdd,\qquad d\ne b.
\]
There are two moves to completion, three per whole round. The starts are $[b=4]+[d=4]$ to completion and $[b=4]+2[d=4]$ over the round. The two outsider choices have equal mismatch count.

**Using exactly two arms.** Each such schedule alternates. On arms 2 and 3 the least maximum, ending at 233, is
\[
                   C=6+\max(3kw,\ 3f+(3k-3)w).
\]
The last outsider costs only one mismatch at move $3k-1$, below this maximum. Earlier completions are dominated by the penultimate stop. For a schedule alternating with 4 call $422$ or $344$ a bad stop on its respective pair, meaning mismatch three. Among the last two stops one is bad. The cumulative starts at that bad stop are at least $k+1$. Indeed the number at the end of $j$ rounds is one plus three per complete pair of rounds plus one or two for any remaining round. When $j=k-1=2$ this gives four. When $j\ge3$ it gives at least $j+2$. Thus for $f\ge1$ a bad stop on these pairs already defeats the first branch of the quote. At any $f$, the bad stop dominates every earlier outcome on that alternation, including completions, since its intercept and mismatch are largest and moves and starts accumulate. All remaining slopes are at least $k+1$. Hence each viable such policy wins for all sufficiently small $p$ and together they give at most one interval.

**Using all three arms.** If the terminal stop is bad, its price is at least $C$. If the penultimate stop is bad with both 2 and 3 already used, the last two stops again give at least $C$. If the penultimate stop is bad with one of 2 or 3 still absent, the prefix alternates with 4 and its final stop has at least $k+1$ starts. Such a prefix loses at $f\ge1$. For $f\le1$ the terminal stop instead costs at least $6+(k+1)p$, which defeats the quote.

The only pair of consecutive good stops is $244\to433$. Its predecessor is $322$ or $422$. If 3 is still missing at $244$, the same prefix count followed by the terminal mismatch one rules out strict improvement. Otherwise both 2 and 3 are present at the predecessor, since its singleton successor was 2 and the new repeated letter is 4. In this case an alternating prefix on 2 and 3 ending at $322$ attains the best possible maximum. It gives the least bad predecessor price, zero prior starts, and dominates the earlier outcomes by its own final bad stop. Each alternative has the same number of moves there, at least those starts and at least the last two rounds' charges. The precise maximum is
\[
          T=6+\max\left(3f+(3k-6)w,\quad
                    2f+3p+(3k-1)w,\quad f+3p+3kw\right).
\]
In particular the outsider in the **last** round can set the upper endpoint of a bounded price interval. The test $C<Q$ is a tail, $T<Q$ gives at most one interval, and the proper alternations including 4 give at most one near zero. This proves the classification.

| $k$ | $f$ | $w$ | $D$ | Exact strict sets |
|---:|---:|---:|---:|---|
|10|1|$1/78$|3|$(4/13,49/156)\cup(9/26,\infty)$|
|10|$9/10$|$1/1000$|$2527/1000$|$(0,173/3000)\cup(297/1000,299/1000)\cup(3/10,\infty)$|

In the second line the good endpoint $244$ on arms 2 and 4 puts the bad stop at move 27 with fourteen starts. The reversed choice has its bad stop at move 30 with sixteen starts. These yield the first interval's upper endpoint and a smaller bound respectively. The other endpoints follow by substitution into $T$ and $C$. The [literal recurrence tests](../test_composition59_spiralrights.py) compare with the original legal triples at all displayed positive endpoints and representatives of every gap and interval.


### Short horizons and the other duplicate

Here are the additional checks needed to exclude a fourth component with positive move prices even before round three.

For $233$ abbreviate $(233,244,322,344,422,433)$ by $(A,B,C',D',E,F)$ respectively. All transitions are those given above. At one round an outside return using all three arms either ends at a bad stop, ends at $B$ or $F$ with two starts and loses to the first slope, or has form $EA$, a single-slope tail that joins the ordinary tail. Among alternations with 4, $FD'$ loses by comparison with $BE$ whose bad stop costs one less in base and has fewer starts. This leaves $BE, EB,D'F$. If $BE$ can win, $2f+3w<2$. In that case $BE$ and $EB$ both win for sufficiently small $p$. In either case these three give at most two further components.

At two rounds the three-arm alternatives either lose by the same bad-stop comparisons or have suffix $BF$ or $EA$. At $BF$ the last $F$ has at least three starts, hence fails. The only possible costly exception at $EA$ is $BEA$. This gives at most one interval. For the alternations with 4, $D'FD'$ is dominated by $EBE$, whose terminal bad stop has the same four starts. $EBE$ and $FD'F$ can each win only on an interval starting at zero, by the bad stop and subsequent slope comparison. If either is viable then $2f+6w<2$ or $2f+3w<1$ respectively. In either case $BEB$ also wins near zero. Indeed its penultimate bad stop requires $2f+3w<2$ there and its good terminal stop $f+6w<2$. If neither is viable $BEB$ gives at most one interval by itself. Adding the tail still gives at most three.

For $232$ reorder coordinates to put the singleton first, so the demand reads $223$. The six mismatch counts are $1,2,2,3,2,2$. When the outsider has two choices select the smaller mismatch. The alternating no-4 tail uses $A$ as last stop, giving maximum $6+\max(2f+(3k-3)w,f+3kw)$. With all three arms, any endpoint other than $A$ is dominated by this alternation. Ending at $A$ forces a predecessor $C'$ or $E$. Unless the prefix used only 2 and 4, the penultimate and terminal charges again dominate the no-4 choice. In the exceptional case the terminal start count is at least $k+1$ for $k\ge3$, so the quote cannot be beaten. For $k=1,2$ there is just one such prefix. Among proper alternations including 4 replace the other arm by 2 to minimize. The final stop then dominates all others with mismatch two, and has at least $k+1$ starts. Those choices can therefore give at most one interval near zero.

### First has a common comparison point

For **either demand** First has at most one strict interval even when moves are charged. Every eligible policy that wins anywhere also wins at $p=D/k$ when $D>0$.

In the same singleton-first coordinates write $c$ for the unused arm in $abb$. First's interrupted move either changes $a$ to $c$ and returns at $cbb$, or changes one $b$ to $c$ and then the other at return, ending at $acc$. Changing a slot onto the other old arm would require changing that first slot back or accepting an all-equal layout. Thus a full continuation starts a 4 only when 4 was absent, and contributes at most two starts. The next continuation contributes none in that case. An initial 4 costs one and forbids any such start on the first continuation. On the completion branch the count can increase by two when 4 was absent or by at most one when present. Consequently by round $j$ every returned or completed history has at most $j+1$ starts. This follows by pairing consecutive rounds charged two then zero, with the possible final completion charged one after a two.

Every history after the first transition has at least one start. The only zero-slope candidate is an immediate stop without 4. On $233$, the $A$ mismatch is zero while from $C'$ both possible first returns still have mismatch three. On $223$ the respective counts are one and two, and each first return has at least the preceding count. Thus an immediate zero-slope charge is dominated. Each effective row of each policy now has slope in $[1,k+1]$. Relative to the quote, every such row decreases weakly up to its kink and increases weakly afterward. These inequalities pass through maxima and minima. This proves the claimed interval result including the one-sided case $D=0$.


At $w=1/78$ the separate positive-charge [symbolic tables](../artifacts/campaign59/spiralrights.json) use a fifth coordinate $d$ for the intercept increment. Read a row as $(a+dt)/78+(b+rt)p+cf$. For both Busy targets the symbolic closure starts at four and adds six moves every two rounds. For First the attempted two-round stabilization did not close through sixteen. The archived maxima there cover each of the sixteen horizons. The slope proof needs no periodicity on those lists.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

In the damaged angular and physical readings, the first usable question gives a budget for each remaining branch. A weighted distinction count can price a complete menu, but at seven subsequent silent-fault windows the 61 candidate lists still miss physical continuation. In reverse, a direct check of which histories can continue strips the apparent complexity from the tariff calculation. The maximum possible slopes relative to the quote are controlled by a two-step start restriction in First. Busy can exceed it, and its last two transitions supply the exact interval that reappears when movement is priced.

## Research omissions and constraints

### Policy restrictions

None here.

### Interrupted investigations

The initial direct SAT and numerical integer-programming searches for minimum installed stock were stopped after expensive trials. A first Python covering search was also retired in favor of a weighted branch bound. The numerical dual suggested the integer weights. All exclusions and all attaining trees use the exact finite checks above. No interrupted computation supplies a lower bound.

### Mathematical obstacles

Minimizing stock while also changing the trusted initial question remains open. The all-horizon tariff proof uses the job-start rule, the specified two targets and caps, and zero additional stop fees. Different caps, a movable first quote intercept or delayed revelation of the activation price could alter the bound.

### Technical limitations

The positive-move tables for First retain finite horizons only. The proof of a single interval covers every horizon independently of them.

### Scope deviations

No timing comparison was used. Continue public precommitment after the first two answers and a paid late switch of the unknown fault model.
