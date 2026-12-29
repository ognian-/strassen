# An exact three-client deadline on the Niven walk

[Question](fiftyseven/nivenwalk.md) · [Predictions after one lost reading](fiftyseven/niventhree.md) · [History and proof of the precision law](lvii_pilot/niven_characters.md) · [Translated knots](campaign57_nivenclock.md) · [Tests](../test_composition57_nivenwalk.py)

The arithmetic level required at an individual site and the number of such purchases answer different questions. On 24 ticks one can determine an unknown action from two paid readings without determining the point it acted on. The obstruction to choosing a client late involves **all three clients**. It persists under arbitrarily many erased or false readings.

## Physical receiver

Keep the positive multiplicity $k$ fixed. Use the same primitive generator, starting at zero. At each tick buy at most one squared reading raised to $k$, with the cost equal to the smallest level of the common integral chart that distinguishes its two values. Below this price it conveys no information. One receiver observes 15 or 33 at $ja$ or 55 at $5^uja$, with $u\in\{0,1\}$ hidden. No phase is reset. Schedules are fixed before readings, apart from the disclosure of which question to answer.

Number the four mirror representatives $(1,5,11,7)$ by $(x,y)=(0,0),(1,0),(0,1),(1,1)$. Write $A=x,B=y,C=x+y,D=x+y+u$ over the binary field. Complementing a column by a known constant is free. The [exact reduction](fiftyseven/nivenwalk.py) evaluates every probe at every date before discarding constants. With $e=v_2(k)$ the prices $(a,b,c)$ are $(2,3,4)$ for $e=0$ and $(e+3,e+3,e+4)$ otherwise.

| Tick modulo 12 | 15 | 33 | 55 |
|---|---|---|---|
|1, 5, 7, 11 (U)|$A$ at $a$|$B$ at $b$|$D$ at $c$|
|2, 10|$A$ at $c$|constant|constant|
|3, 9 (Q)|$C$ at $c$|$C$ at $c$|$D$ at $c$|
|Other|constant|constant|constant|

At tick three both references read the same quadratic unit pair as the transported probe at one. Thus $u=C+D$ costs eight at odd multiplicity. At the stationary menu all three probes were needed, costing nine. The identity requires a shared character. For independent primitive starts $a_0,b_0$ at the two probes the answer is correct on exactly 32 of 64 ordered pairs, for either action. Equality of the character is equivalent to $a_0=b_0$ **or** $a_0=-b_0$ modulo eight. These are disjoint gates of size 16. The indicator sum is a literal inclusion circuit. Identifying the mirror class on 24 instead keeps 16 pairs and requiring equality on 24 keeps eight. The coarsest valid wiring accepts all 32. This is the pullback of the shared-address constraint of the [six-step test](lvii_pilot/niven_characters.md#the-extra-information-in-three-simultaneous-observations). With no shared address the action merely permutes the samples and even repeating an anonymous marginal forever fails.

## First two frontiers

The entries are (last tick, sum of levels). [All purchases](../artifacts/campaign57/nivenwalk.json) include tick, row, price and target. [Disclosure bills](../artifacts/campaign57/nivenjoint.json) include the actual common prefix and three continuations.

| $e$ | Lost | Point | Action | Both |
|---:|---:|---|---|---|
|0|0|(2,7), (3,6), (5,5)|(3,8)|(3,11), (5,9)|
|0|1|(3,11), (5,9)|(7,19), (9,16)|(7,19), (9,17)|
|1|0|(2,9), (5,8)|(3,10)|(3,14), (5,13)|
|1|1|(3,14), (5,13)|(7,24), (9,20)|(7,24), (9,23)|

For $e>1$ add $e-1$ per purchase on the $e=1$ frontier. At every deadline from first feasibility the winning cost at $e=1$ also uses the fewest taps. To verify these minima, keep the four row counts capped at one plus the loss budget and minimize the bill on each state at each tick. The update tries waiting and each available purchase. Extra copies past the cap can be removed. The distance test below is exact and the unrestricted minima are reached by nine.

At horizon nine, one lost tap and odd multiplicity the clients can agree in pairs through ticks 4, 6, 4 in table order. Together they must choose **before tick one** to stay at their respective optima. The smallest worst excess over these optima is one from ticks 1 through 6, four from 7 through 8 and eight at 9. The [backward calculation](fiftyseven/nivenjoint.py) minimizes the remaining bill separately on every reachable count state, adds the best prefix bill and takes the maximum of the three excesses before minimizing over that state. All witnesses retain the physical dates and the same erasure convention.

## Arbitrary damage

Let $h=1+L+2E$, with up to $L$ erased readings at reported positions and $E$ arbitrary false readings at unknown positions. For any two different requested answers, their observation words must differ in at least $h$ places. Necessity follows by erasing up to $L$ differences and splitting the rest between the two adversaries. Sufficiency follows by the triangle inequality after deletion. This argument also covers nonbinary false outputs.

Write $i,j,l,d$ for purchases of the four rows. Taking all differences of the three hidden bits gives precisely the constraints below.

* Point requires $i+l,j+l,i+j\ge h$. The unknown operation can always be changed so that $D$ agrees.
* Action requires $d,i+l,j+l\ge h$. The fourth comparison gives $d+i+j\ge h$ automatically.
* Both requires all four inequalities.

Put $s=\lfloor h/2\rfloor,r=h-s$. Each optimum uses only U for the first two rows. The strict inequalities $\max(a,b)<c<a+b$ force the following counts. For point, fixing $l\le s$ forces at least $h-l$ each of $i,j$, so cost decreases up to $s$. For $l>s$ the extra $C$ can save at most one of $A,B$ per increment once $i+j=h$, with at most one such saving needed at the transition. For action the unconstrained sum makes $l=h$ cheapest.

| Client | $(i,j,l,d)$ | Price |
|---|---|---|
|Point|$(r,r,s,0)$|$r(a+b)+sc$|
|Action|$(0,0,h,h)$|$2hc$|
|Both|$(r,r,s,h)$|$r(a+b)+(s+h)c$|

**Theorem.** For $h\ge2$ the first common horizon for these separate minima is $T=6h-3$. The last ticks through which one common schedule can remain individually optimal are

| Clients | Latest free disclosure after tick |
|---|---:|
|Point and action|$6s-2$|
|Action and both|$6s-2$|
|Point and both|$4h-2-2[h=3]$|
|All three|just before the $s$-th U|

The first forced excess with all three is **exactly one** at every positive multiplicity.

Indeed the $h$-th Q date needed by action occurs at $T$. By then there are $2h-1$ U dates and $h$ Q dates. This fits the two other demands since $2r\le2h-1$ and $2r+s+h=3h-s\le3h-1$. The odd dates have types U,Q,U repeated. Every Q is compulsory for action.

For either pair containing action only $s$ Q dates and at most $2h-1-2r=2s-1$ U dates can occur in their common prefix. Both bounds are attained just before U number $2s$. Buy $C$ on those Q dates and either wait at all those U dates (with point) or buy $D$ on them (with both). In the latter case at most $h$ such purchases were made and there are enough free remaining positions for all remaining $D$.

Point with both must leave at least $h$ odd dates for $D$. The first $2h-1$ odd dates contain $\lfloor 2h/3\rfloor$ Q dates. This fits $s$ Q and $2r$ U exactly when $h\ne3$, by splitting into the six residue classes. At $h=3$ there is one U too few. Use the first four odd dates for three U and one Q, leaving a U to complete point and three more odd dates for $D$.

With all three, U dates before disclosure must be blank. The both client can afford exactly $s-1$ blank odd dates in total. Until the $s$-th U the number of Q dates is at most $s$. Buy $C$ at each and wait elsewhere. The remaining U and Q capacities cover all three requirements. For the excess at the next U there are two explicit continuations.

1. For odd $k$ buy $A$ at this U. Point and both still attain their minima. For action replace one $C$ with $A,B$ at extra cost $a+b-c=1$. At least one Q remains for $D$, and there are at least $h$ U dates left for $B$ and other $D$.
2. For even $k$ leave the U blank. Only both needs repair. Buy one $A$ on an even date of type 2 or 10 after disclosure, at extra cost $c-a=1$. Such a date occurs by $T$ (at $h=2,3$ use tick two, and for $h\ge4$ the remaining interval contains a full period). The other $2r-1$ U and $s$ Q purchases fit with all $h$ copies of $D$.

[Full transitions](fiftyseven/niventhree.py) through $h=6$ use the physical prices at $e=0,1,5$. [The larger count checks](../artifacts/campaign57/niventhree.json) independently reserve the required inventory for every suffix. The theorem concerns a deadline fixed to the earliest common horizon. Allowing extra time, early feedback from a damaged receiver, or a changing hidden address defines different games.
