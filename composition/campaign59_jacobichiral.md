# The third substitution and an actual collision

[Prediction](fiftynine/jacobipuncture.md) · [Real inequalities](fiftynine/_jacobicones.py) · [Collision maps](fiftynine/jacobichiral.py) · [Data](../artifacts/campaign59/jacobichiral.json) · [Checks](../test_composition59_jacobichiral.py)

**The LVIII ray attains the maximum over the entire nonnegative tariff region for every first order $i\ge11$.** A separate experiment on the level-one Heisenberg current gives a decision that survives one multiplication by a collision parameter and disappears at two. The two results have separate hypotheses. A costed tree must specify its Laurent expansion and its observation date.

## Full tariff region, eventual maximum

Keep the [anonymous two-game contract](campaign56_latermark.md), with fresh cells, shared flags and hidden actual charges. Consider downstream order three. Let $S,H$ be the optimal shown and hidden costs, $g_i$ the supremum of $H-S$ over $p,u,v,d\ge0$, and $h,l$ the two individual minima in the second game with two flags. Write $C(a,b)$ for one second-game tree simultaneously fitting both ceilings. The result is
\[
 g_0=0,\qquad 8\le g_1\le22,\qquad
 \frac{28i}{i+3}\le g_i\le\max\left(22,\frac{28i}{i+3}\right)\quad(i\ge2).
\]
The [previous ray](campaign58_choices.md#the-three-substitution-mark-on-a-whole-tariff-ray) supplies every lower bound. The first ten positive orders remain an optimization question over unrestricted tariffs. Separately, the plain two-flag price below is exact at every positive downstream order for $p\ge17$.

### A terminal exclusion on a smaller region is enough

Put $W=\max(9+u,8+v)$ and $x=d-2p+25$. For $p\ge17$ let $h_0$ be the optimum ignoring the $d$ surcharge, holding all other prices fixed. Both marked minima are at least $h_0$. The finite terminal calculation gives
\[
 h_0\ge\min(7p-2,W+100),\qquad
 x\ge0,\ h<7p\ \Longrightarrow\ W+101\le h,\quad C(h,h+d).
\]
All three exclusions use [the two-flag graph](fiftythree/_serial.py). It has 1,234 vertices at order three. With zero or one flags, compute optimal costs at $p=17,500$ on every state. Equal bills below 500 exclude the need for any pair on an optimal 500 tree and give constancy for $p\ge17$ by monotonicity. The initial values at these balances are 92 and 101.

While both flags remain, record the vertex, ordinary integer amount $m$, number of pairs $n$ and counts $a,b$ of chargeable answers for marks zero and one respectively. At a terminal or a first invalid path, include the appropriate invalid premium once and on invalid add the just-verified continuation with one flag. Compare the resulting base bill plus $kd$ to $w$, using $k=0,a,\max(a,b-1)$ for the plain, mark-zero and common tests respectively. The last choice is exactly the joint ceilings $w,w+d$. At a request take conjunction over answers. At the vertex take disjunction over legal requests. Thus the finite formulas test existence of a tree, including branching on an invalid reply. These formulas have 2,311, 3,107 and 3,785 distinct recursion states. The three tests for a counterexample over the reals are

* plain feasible, $w<7p-2$ and $w<W+100$,
* mark-zero feasible, $x\ge0$, $w<7p$ and $w<W+101$,
* mark-zero feasible, $x\ge0$, $w<7p$ and common infeasible.

Z3 returns unsatisfiable on each quantifier-free linear real arithmetic formula. The replay stores statuses, with no independent solver proof object. A stronger initial prediction with $7p-1,W+101$ fails. For $(p,u,v,d)=(92,73,78,0)/3$ the plain bill is at most $404/3$ while $W+101=135$. One cannot apply the high-mark conclusion across the whole region. At $(20,10,40,28)$, $h=157>7p$ and the three efficient pairs remain $(157,213),(160,160),(185,157)$. The [earlier general theorem](campaign57_choices.md#a-third-substitution-and-a-supplier) $C(h+3,h+d+3)$ is still used below.

### A first-flag bound at every positive downstream order

There is a stronger analytic inequality than the first computed exclusion. Write $X=9+u,Y=8+v$. For any positive order $j$ and $p\ge17$ let $A_j=(2j+1)p$, $B_j=25(j+1)$, $R_X=B_j+X+1$ and $R_Y=B_j+Y$. Ignoring $d$, the minimum $h_0(j)$ satisfies
\[
 \max\{\min(A_j+22,R_X),\min(A_j+20,R_Y)\}
 \ \le h_0(j)\le\
 \min\{A_j+22,\max(R_X,R_Y)\}.
\]
In particular the bounds give the **exact** price whenever $X+1\ge Y$ or $R_Y\le A_j+20$. The gap elsewhere is at most two.

For the lower bound select one axis, write $c$ for its ordinary price, $t=17-c$ for the other, and $W_c$ for $X$ or $Y$ accordingly. Observe that $p\ge c+t$. Track a pivot cell and two rivals, each differing only in one coordinate. A duel of two surviving cells with allowances $a,b$ needs at least $a+b+1$ valid distinctions in the worst case. The adversary can spend one allowance on each such vote while preserving both candidates up to the last. Anonymous unseen names can be assigned on their first occurrence.

Before a single request on the selected axis, reply at the pivot on the other axis. On pairs give the pivot through the first $j$ pairs, then the rival differing on the selected axis through pair $2j$. If a further pair is asked before any selected single, give a flag at price $p+4$. The two surviving cells can be distinguished only by asking for the selected coordinate. Spend the remaining flag and require a valid distinction. The total reaches $A_j+4+2c$.

Otherwise answer the first selected single request by a flag at price $W_c$. The selected coordinate is still unknown. Spend the second flag on the next request involving that coordinate, at price at least $c$. The following count excludes these two flagged requests. Suppose $n$ pairs have arrived before the first flag, and the other axis has received $r$ votes, counting pairs. If $r\ge j+1$, the other coordinate has been determined. On the selected axis the two allowances sum to $2j-n$, even if the pair answers have switched. The remaining duel forces at least $2j+1-n$ more valid requests of cost at least $c$.

Otherwise both rivals survive with pivot allowance $j$. Continue the valid pivot replies until a vote would resolve one axis. If it resolves only that axis, the other axis with $k$ previous votes still needs $2j+1-k$ valid requests by the same duel. The first coordinate resolved has already cost $j+1$ votes. In the only simultaneous case, a pair with $j$ previous votes on each axis, answer instead with the rival that differs on the selected axis. The remaining allowances on this duel are $j-1,0$, forcing $j$ further distinctions. In every case the axes cost at least $j+1$ and $2j+1$ valid votes in some order. Counting a valid pair at $c+t$ and using the cheaper assignment gives $9(j+1)+8(2j+1)=B_j-8$. Adding $W_c+c$ gives the respective $R_X,R_Y$. Either choice of selected axis gives a lower bound.

For the simple upper bound ask rows to resolution, then columns. With $k$ wrong valid row replies this needs at most $j+1+k$ valid rows and $2(j-k)+1$ valid columns. Their total is at most $25j+17-7k$. A first invalid on a row costs $X$ with the second costing at most nine. A first invalid on a column costs $Y$ with the second costing at most eight. This proves the claimed $\max(R_X,R_Y)$.

For the balanced upper bound $A_j+22$ use the [order-one strategy](campaign55_marginal.md#exactly-what-is-needed-from-the-second-game) at $j=1$. At $j\ge2$ ask pairs until resolution or the first invalid, obtaining at least $2j-1$ valid pairs if needed. If the first invalid has occurred by then, each surviving cell must have appeared at least $j-1$ times. At most two survive, with remaining allowances summing to at most one, except possibly three at $j=2$ with all allowances zero. Two simple distinctions cost at most 18. The two flags cost at most $p+4,p$. If the first invalid occurs after $2j$ valid pairs, at most two cells survive with zero allowance. One simple distinction and another possible invalid cost at most 18. This construction works even for arbitrary $d$ since simple votes occur only after a flag.

Thus at order three the plain exclusion improves to at least $\min(7p+20,W+100)$. The exact value at the earlier fractional counterexample is $403/3$. The [additional check](fiftynine/jacobiorders.py) evaluates the scalar graph at three downstream orders, moving either first-flag price through the crossing $A_j-B_j$ when that is an allowed price. The other two real-arithmetic exclusions still carry additional information about the mark and common tree.

### Closing the two-unit gap by revealing a duel one vote later

For $j\ge1$ put $T_j=A_j+20$ except at $j=1$ where $T_1=\max(A_1+20,2p+39)$. The exact price has a third term
\[
 \boxed{\displaystyle
 h_0(j)=\min\{A_j+22,\ \max(R_X,R_Y),\
            \max(T_j,\,(j+1)(p+9)+X)\}.}
\]
Let $D=(j+1)(p+9)+X$. This term is needed. Fix $p=17,j=3$ and $Y=41$. As $X$ increases from 34 through 38, the predicted excess over $7p$ is $20,20,21,22,22$. The [test](../test_composition59_jacobiorders.py) verifies the same transition at $p=23$ and $100$ with both premiums shifted by the formula. Its [archive](../artifacts/campaign59/jacobiorders.json) also tests orders one and two, for a total of 111 scalar price checks across the two sets of prices.

For a new lower bound, answer the first $j$ pairs at the pivot. If any single request occurs **before** pair $j+1$, use the previous column adversary. Its first flagged column costs the branch at least $R_Y$. The other possibility in that adversary, flagging pair $2j+1$, includes an extra valid single row before it, so costs at least $A_j+20+9$. Until the first single, both adversaries give identical replies.

If instead pair $j+1$ comes first, reply with the rival row in the same column. Only the pivot and this rival survive. Give rival replies on further pairs through pair $2j$. If a single occurs after $n\ge j+1$ pairs it must be a row. Flag it at cost $X$. The remaining duel and flag then force at least
\[
        np+X+9(2j+2-n)\ \ge D .
\]
If the next pair after $2j$ arrives undisturbed use the row adversary for $A_j+22$. Altogether the extra lower bound is $\min(A_j+22,R_Y,D)$. Combining it by maximum with the two coordinate lower bounds yields the boxed expression with $A_j+20$ in place of $T_j$ since $R_X\le D$. The exceptional first order is treated below.

For the matching third strategy start with pairs. After $j+1$ valid pairs and no flag the viable cells are precisely the cells that have occurred. If there are exactly two in different rows, switch to single rows. The two remaining allowances sum to $j-1$, so $j$ valid votes and the two flags cost at most $9(j+1)+X$. This branch attains the ceiling $D$.

Otherwise continue pairs. If there were three or more different replies among the first $j+1$, then $2j$ valid replies leave at most one viable cell. Two survivors would each have to occur at least $j$ times. Thus a still unresolved branch at $2j$ valid pairs without a flag has two different columns in the same row. Ask one further pair, then if it is flagged use a column distinction, repeated after an invalid. This fits $A_j+20$.

For $j\ge3$ an earlier first flag on any paired branch has a separate bound. If it arrives after $2j-1$ valid pairs, at most two viable cells remain with total allowance at most one, so two simple votes and a possible flag cost at most 27. The whole bill is at most $A_j+31-p$. If it arrives earlier, obtain $2j-2$ valid pairs if needed. Each viable cell must have appeared at least $j-2$ times. Two survivors have total allowance at most two. With three or more survivors, the sum of all their allowances is at most $(2j-2)-3(j-2)=4-j\le1$. In that case three simple votes suffice. If all allowances are zero, two suffice. Otherwise ask a nonconstant coordinate. A reply different from the one remaining positive-allowance cell leaves all allowances zero. A matching reply restricts all survivors to a single coordinate value, with total allowance at most one. Two votes on the other coordinate suffice. Thus this branch fits $A_j+31-p$ if both flags occur on pairs, and $A_j+40-2p$ if only one does. This proves the third strategy.

**The two smaller orders.** At $j=2$ switch to simple votes after the first invalid pair if it arrives before four valid pairs. At zero or one preceding valid pairs, say $n=0,1$, the ordinary rows-first count above is at most $67-9n$. At least one row vote has already been supplied when $n=1$, and a wrong row still reduces the column allowance. The extra flag costs at most nine. The total $(n+1)p+4+67-9n+9$ is at most $5p+20$. At two valid pairs there are two possibilities. A repeated pair leaves one positive allowance two, and two distinct pairs leave two positive allowances one. In the first case ask either coordinate. A matching reply leaves a single coordinate duel with possibly many zero-allowance rivals, needing at most three votes. A different reply leaves at most one unit of total allowance. In the second case ask a coordinate separating the two special cells, again leaving total allowance at most one. Thus four valid simple votes suffice. The bill $3p+4+36+9$ fits. At three valid pairs use two simple distinctions, as in the paired upper bound above.

At $j=1$ a single valid pair with one remaining flag has **exact continuation cost 35**. The named cell has allowance one. Every other cell has zero. Without flags the exact cost is 26. An initial row can receive a different row, leaving all zero together with the original cell and a whole alternative row. Resolving that set requires a pair or two coordinates. An initial column can match, leaving a row duel requiring two valid votes. An initial pair can receive a rival in the same column, leaving one row vote. These give at least 26 in all cases. Rows first attain 26, with a matching row requiring at most two further columns. With a flag, answer a row or pair by a flag immediately. A column can match and leave the row duel with its flag intact, still costing at least 35 in total. The same row strategy with repetition attains 35.

Thus the first-order paired branch can cost $2p+39$ if the flag arrives on the second pair. It costs at most $p+4+51$ on the first by rows first with one remaining flag. Both fit the corrected $T_1$. For necessity use the earlier argument to the first $j+1=2$ pairs, then **flag** pair two instead of giving a rival reply. The lower bound becomes $\min(A_1+22,R_Y,2p+39)$ in addition to the earlier bounds. Taking their maximum gives the stated formula. This correction can be active only for $17\le p<19$ and is attained at the order-one $p=17$ test prices.

The earlier sufficient stopping test waited for two viable cells with low substitution balances. The exact test instead checks **which coordinate** can settle the duel as soon as the first $j+1$ replies disclose the entire viable set. A third distinct response then protects against a late switch of the costly coordinate. This gives another reason to retain the arrival set in the [fifth-count problem](campaign59_jacobipuncture.md#which-seven-reached-the-fifth-count).

### Turning the exclusions into an all-order bound

A common terminal tree at most $c$ above both individual optima gives loss at most $c$ by retaining the first policy. With fewer than two flags no terminal charge depends on the mark. For all $p$ there is a uniform balanced tree at most $7p+22$. For $p\le9$ use at most nine pairs and pay at most one premium four. Otherwise use the [five-valid-pair endgame](campaign58_choices.md#the-three-substitution-mark-on-a-whole-tariff-ray). After the first invalid, if five valid pairs have been obtained, two surviving cells have substitution balances summing to at most one. Two simple distinctions suffice at cost at most 18. A second invalid costs at most an additional $p$. At six valid pairs only one simple distinction is needed. This yields the stated bill independently of $d,u,v$.

At $p\le17$ and $d\le5$ use any individually optimal terminal tree. No path charges the same name more than four times, since afterwards all other rows have been eliminated and another row question admits an unchanged reply. Its excess in either direction is at most 20. At $d\ge5$, the computed minima at $(17,0,0,5)$ are 123 and 120. Every path at the new prices costs at least $p/17$ times its cost there, so the balanced common tree loses at most $22+7p-120p/17\le22$.

Now fix $p\ge17$. At $W\ge7p-80$ both terminal minima are at least $7p+20$, so the balanced tree suffices within two. Otherwise $W+101\le h+1$. Also $h\ge110$ by the explicit all-zero surcharge test at 17.

Let $q=p-9$, $A=(2i+1)p$, $P=25i+p+id$ and $R=25i+17+(i+1)d$. For $i\ge1$ the same [row-first and pair-first valid counts](campaign56_latermark.md#upper-bound-for-every-first-order) give
\[
 H\le h+R+3,\qquad H\le h+P+\max(4,122-h-id).
\]
Here a first invalid on a simple request costs at most $W$ and the new continuation 101 fits in $h+1$ after that payment. The second invalid is covered by the drop from 101 to 92. A flagged first pair followed by simple questions costs at most $p+4+25i+17+101$. On valid replies the extra unit in 4 arises from $8-7k-(i-k)d$ at $1\le k\le i$ wrong row replies, after the common terminal allowance $h+d+3$. For the balanced first strategy, the first game has at most $2i+1$ valid pairs. Even two invalid pairs plus the 92 downstream bill fit in $7p+22$ here, since $2p+4+92\le7p+22$. Thus $H\le A+7p+22$.

For $d\le q$ the [valid answer lower bound](campaign55_marginal.md#upper-bound-for-all-first-orders) $S\ge h+\min(P,R)$ now gives loss at most 12. For $d>q$ it gives
\[
 S\ge h+P-\max(0,L-i,ix),\qquad L\le\max(9,x-7).
\]
When $ix\le8$ the correction is at most eight, and the pair-first excess is at most four since $d>q\ge8$. In every remaining case $ix>8$, $S\ge h+A$ and $x>0$. If $h\ge7p$, the balanced bound gives loss at most 22. If $h<7p$ use the sharper common ceiling $h,h+d$ and $W+101\le h$ proved above. The only possible excess over $h+P$ is now $[i=1]$ on the rival path. The first flagged pair fits because $id\ge i(2p-25)+ix>17$.

Finally apply the same valid lower bound to the second game itself at order three with zero continuation. It gives $h\ge7p+\min(0,3x-6)$. Thus in the last case
\[
 H-S\le\min(ix+[i=1],\max(22,28-3x)).
\]
For $i=1$ the bound is at most 22 in this case. For $i\ge2$ the crossing of $ix$ and $28-3x$ proves the claimed upper bound together with the other regions. Equality on the held ray from order 11 follows.

## Actual collision maps and the date of the signal

Use the level-one Heisenberg current on the formal line. In the polynomial Fock space on $a_{-1},a_{-2},\ldots$, take $a_{-n}$ as multiplication, $a_n=n\partial_{a_{-n}}$ for $n>0$, $a_0=0$ and $J(z)=\sum a_n z^{-n-1}$. Moving the annihilation part past the creation part at another site produces $\sum_{n\ge1} n w^{n-1} z^{-n-1}$, the expansion of $(z-w)^{-2}$. Moving one field at a time gives the Wick formula by induction. Each contraction is central. The coefficient of each normal product is the sum over partial pairings of the discarded fields with kernel the product of those inverse squares.

For disjoint blocks first expand within each, then glue by all cross contractions of the unmatched labels. Every partial pairing occurs once since its within-block and crossing edges are unique. This is the factorization of these current products on the complement of the diagonals. The checker verifies every two-block split through six labeled insertions, giving 76 terms at six sites. Collision maps use formal expansions of the rational kernels and Taylor expansion of the uncontracted fields at the chosen site. These are explicit maps for this current family, with no claim about arbitrary chiral algebras.

Place $A,B,C$ at $x+y,y,0$. Project onto the undifferentiated one-current coefficient at zero. The normal three-current product drops out. The three contractions give
\[
 F=x^{-2}+y^{-2}+(x+y)^{-2}.
\]
Fuse AB first by expanding the mixed term in $x/y$, or BC first by expanding in $y/x$. The expansions have the same continuation as rational functions. Their coefficients of $x^0 y^{-2}$ are **2 and 1**. Thus a common rational answer is possible, while a common scalar answer to that coefficient is impossible if the requested fusion tree is hidden. One bit naming the chamber suffices. For example in the first expansion the mixed term is $\sum_{m\ge0}(-1)^m(m+1)x^m y^{-m-2}$. The second has the variables exchanged.

As a new coupling, let each invalid reply delivered before the gate multiply the observed section by the collision parameter $x+y$. Read the coefficient at $(0,j-2)$ after $j$ invalids. This models an instrument losing one pole order at a time. Both chambers keep their original interpretation as the AB and BC customers of [gate 66](campaign58_choices.md#buying-the-supplier-signal-at-an-actual-node), retaining request 107/60/01, reduction 12 and a common physical tree. Prior scalar supplier acceptance is an independent control. Repricing on all previously legal empty and singleton activations gives

| Invalids before observation | Chamber replies | Before activation | After activation |
|---:|---|---:|---:|
|0|2 and 1|524|536|
|1|2 and 1|524|536|
|2|3 and 3|536|536|

After one invalid the surviving simple pole still reveals the required action. After two, multiplication has removed the entire mixed pole. The expansions then agree in every coefficient, so no additional inquiry on that section can restore the 12-unit saving. The board in turn tells us which loss of a coefficient has an actual operational consequence. If the instrument is read before a possible second invalid it must retain the bit through activation. This intervention imposes the multiplier on the channel. The factorization law itself imposes neither a monetary tariff nor the coupling between flags and multiplication.
