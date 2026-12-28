# Campaign LVI · An extra downstream substitution lowers the limiting price from 30 to 29

[Rules and order-one proof](campaign55_marginal.md) · [Prediction](fiftysix/decision_protocol.md) · [Certificate](fiftysix/latermark.py) · [Exact data](../artifacts/campaign56/latermark.json) · [Checks](../test_composition56_latermark.py)

For anonymous orders $(i,2)$ let $g_i$ be the supremum of the saving from disclosing the internal mark over **all nonnegative real tariffs**. Then $g_0=0$ and
\[
\boxed{g_i=\frac{29i}{i+2}\quad(i\ge9)}.
\]
At $1\le i\le8$ the proof gives $(31i-18)/(i+2)\le g_i\le23$. In particular the [forecast](fiftysix/decision_protocol.md) of growth past 30 fails. This proof uses finite exact linear-arithmetic checks only in the order-two downstream game. The sharp part for all sufficiently large $i$ needs no enumeration of the first game.

Retain the [LV game](campaign55_marginal.md). Valid replies cost $9,8,p$ according to the request, and only valid row answers naming the marked row carry the extra $d$ while both flags remain. Invalid replies use a flag. Their first prices are $X=9+u,Y=8+v,Z=p+4$. The next invalid costs just the request. The true cell and allowance are fresh on each side of the join. Names appear in disclosure order, first row 0. A request admitting a valid self loop is forbidden. In game one the mark is 0. Pass mark 0 on true row 0 and mark 1 otherwise. The balance is known, and actual charges are hidden. Write $H$ and $S$ for the minimax bills with internal mark hidden and shown, respectively. If the first order is zero the mark is determined.

## The new terminal certificate

In game two with both flags let $h,l$ be the two individual minima. Write $C(a,b)$ when **one tree** meets the two ceilings. Any common terminal pair within $c$ of the two minima gives $H-S\le c$ by keeping the first strategy and changing just the continuation.

For $p\le17$ both minima are at least $5p$. Indeed at $p=17$ and with $d=u=v=0$ the recurrence gives 85. Decreasing $p$ scales every possible bill by at least $p/17$. For $p\ge17$ both are at least 85.

At every $p$, $C(5p+22,5p+22)$ holds. For $p\le9$ use pairs only, at most seven requests. Otherwise ask pairs until resolution or the first invalid. Without invalids five votes suffice. If the first flag arrives before three valid pairs, continue pairs through three valid ones. After three, a viable cell must have appeared at least once. If three distinct cells survive, all allowances are zero and two simple distinctions suffice. For two remaining cells the allowances sum to at most one, so two simple distinctions suffice again. A second invalid on a pair costs $p$, leaving 18 for these simple votes. A second invalid on a simple request costs at most nine. If the first flag arrives after three valid pairs use the same endgame. After four valid pairs at most two viable cells remain, and if two then both allowances vanish, so one simple vote and at most one further invalid suffice. No surcharge $d$ can occur on these simple votes. Thus $H-S\le22$ through $p=17$.

For $p\ge17$ the following statements were verified over the entire remaining tariff cone.

1. With zero or one flags left the costs are 67 and 76. If $\max(X,Y)\ge5p-76$, then $\min(h,l)\ge5p-1$. Otherwise $h\ge\max(X,Y)+75$.
2. Always $C(h+1,h+d+1)$. The one is necessary. For $(p,u,v,d)=(100,156,5,93)$ the efficient pairs are $(417,511),(427,420)$.
3. When $d\ge2p-25$, $C(h,h+d)$ holds. If also $\max(X,Y)\le5p-76$, then $h\ge\max(X,Y)+76$.
4. For $p=100,u=0,v=10,d=175+z$, $0\le z\le13$, the entire efficient menu is
\[
 (493+2z,615+2z),\qquad (522,522),\qquad (606+z,431).
\]

[Construction of the finite proof](fiftysix/latermark.py). Use the [anonymous graph](fiftythree/_serial.py) of 272 vertices, with one fresh row and column available until named. At balances below two solve the scalar recursion at 17 and 500. The values agree everywhere and are below 500, so each minimizing action at 500 can be implemented without a pair. Monotonicity then proves equality for all $p\ge17$. With both flags keep the vertex and accumulated ordinary amount $m+np$, plus counts $x,y$ of potentially charged replies. At the end compare the two totals with their ceilings. On an invalid include its price and the verified scalar cost at the next vertex. Take a conjunction over all replies to a request and a disjunction over legal requests. For example $C(w+c,w+d+c)$ uses just the test $m+np+\max(x,y-1)d\le w+c$ at a valid end.

The [six unsatisfiability checks](../artifacts/campaign56/latermark.json) ask for violations. For statement 1 even omitting all $d$ charges suffices at the two flag thresholds. For 2 and 3 allow $w$ to be any achievable upper bound at mark 0, and demand failure of the stated common continuation with $w$ in place of $h$. For 4 compare feasibility at two arbitrary real ceilings with the upward closure of the three displayed points in both directions. The implication for order one from LV cannot simply be presumed at the next order.

## Upper bound for every first order

By 1 the expensive flag region costs at most 23. Work in the remaining region, $p\ge17$, $\max(X,Y)\le5p-76$. Put
\[
 q=p-9,\quad t=p-16,\quad
 R=25i+17+(i+1)d,\quad P=25i+p+id,\quad A=(2i+1)p .
\]

First $H\le h+\min(R,P)+12$. For $d\ge2p-25$ one has the stronger $H\le h+P+\eta$, $\eta=3[i=1]$. Here are the details of the [valid counts](campaign54_fees.md#upper-proof) with the new bill at a flag. Use the common tree from 2 or 3. In a rows-first strategy with $k$ replies wrong in row the ordinary cost is at most $25i+17-7k$, then at most $i+1$ fees for true row 0 and $k\le i$ otherwise, leaving one fee for the terminal. With a pair first the ordinary bounds become $25i+p-7k$ on row 0 with at most $i$ fees, and $25i+p+8-7k$ otherwise with $k\ge1$ and at most $k-1$ fees. The latter excess after one terminal fee is at most $8-7k-(i-k)d\le1$, at most $\eta$ when $d\ge1$. Repeat a flagged simple question. The first flag and subsequent terminal cost fit within $h+1$ by 1, within $h$ by 3. A second simple flag is covered by the drop from 76 to 67. A flagged initial pair costs in total at most $25i+p+97$, since rows then columns need $25i+17$ before a remaining flag. This fits within $h+P+12$ and within $h+P$ for $d\ge2p-25$ when $i\ge2$. For $i=1$ the same comparison leaves at most three units since $h\ge85$ and $d\ge9$.

For all $i$ another strategy gives $H\le A+5p+22$. Use pairs in game one, followed by the balanced common tree. At the first invalid the downstream allowance falls to 76. If necessary use a simple distinction on the last valid slot once $2i$ valid votes have arrived, since two surviving cells then both have zero allowance. This saves at least $p-9$ toward a possible second invalid of cost at most $p$, or toward a flagged simple vote. Thus $Z+76\le5p+22$ suffices for this branch.

Use the [LV valid-answer lower bounds](campaign55_marginal.md#upper-bound-for-all-first-orders). These force only a terminal bill on true row 0. For $d\le q$ they give $S\ge h+\min(R,P)$. Write, when $d>q$,
\[
 e=d-q,\quad x=e-t=d-2p+25,\quad
 M=25i+p+iq,\quad L=e-\max_{n\ge0,\ n\in\mathbb Z}\min(nq,e-9n).
\]
Then $L\le\max(9,x-7)$ by taking $n=1$. The same valid proof gives
\[
 S\ge h+M+\min(ie,\ i+ie-L,\ it)
      =h+P-\max(0,L-i,ix).
\]
For $x\le0$ the difference is at most 20. At $x>0$ the new terminal statement 3 applies. When $ix\le8$ the difference is at most 11. In the remaining case $ix$ is largest, so $S\ge h+A$ and $H-S\le ix+\eta$.

**The downstream game now supplies its own lower bound.** Take the same valid proof with first order two and zero continuation. It gives
\[
 h\ge5p+\min(2x,2+2x-L,0)\ge5p+\min(0,2x-7).
\]
Consequently the balanced strategy gives $H-S\le\max(22,29-2x)$. Together with $ix+\eta$ and the earlier cases this yields $H-S\le\max(23,29i/(i+2))$, including $i=1$ where $ix>8$ already implies $29-2x<13$.

## A matching lower bound from two different duel estimates

Set $z=(29+\max(0,9-i))/(i+2)$ and use the exact menu in 4. We have $0<z\le13$, $q=91,t=84,e=84+z,x=z,L=9$. Then
\[
 h=493+2z,\qquad
 522-h=\min(iz,i-9+iz,31)>0 .
\]
The valid lower bound gives $S\ge h+A$. Use pairs in game one with the same final simple vote after a flag as above, and take the individual minima in game two. This attains $S=h+A$ since $l=431<h$ and $Z+76\le h$.

When the terminal choice puts at least 522 on mark 0 the same valid lower proof gives $H\ge522+A$ for that choice. It remains to handle $(h,h+122)$. The previous lower proof with a rival terminal surcharge of $d$ would overcharge this tree. Instead consider a row duel with allowances $a,b\ge0$ for the pivot and rival. Subtract $9(a+b+1)$ and the base $h$. The following lower bound uses the **smaller** surcharge 122.
\[
 B(a,b)=(b+1)q+\min(aq+31,be+e-9).
\]
At the boundary set $B(a,-1)=-9a$ and $B(-1,b)=122-9b$. For $U=B(a,b-1)$ and $V=B(a-1,b)$ it suffices to show
\[
 B(a,b)\le\min\{\max(d+U,V),\ q+\max(U,V)\}.
\]
Indeed a distinguishing row reply incurs $d$ on a pivot reply and nothing extra on a rival reply. A pair always costs $q$ above a simple row. When $a=0$, $B=(b+1)q+31$ and $122=q+31$. At $b=0,a\ge1$ the required excess over $q$ is $e-9$. For $a=1$ the single row with pivot achieves it, and the pair with rival more than pays for it. For $a>1$ the rival already gives the full bound. In the interior, after subtracting $(b+1)q$, the single-row pivot branch gives $\min(aq+31+e,be+e-9)$ and the paired rival branch gives $\min(aq+31,be+e-9+q)$. This proves both inequalities. The number 31 comes from the rival surcharge beyond one paired vote, while $e-9$ comes from the pivot with one error available.

Insert $r=31,s=e-9$ in the [LV three-cell argument](campaign55_marginal.md#when-a-pair-is-cheaper-than-a-charged-row). For clarity, before the first pair give pivot replies, introducing name zero. Completing the row first gives at least $h+R$. Completing the column after $u>0$ single rows leaves a duel $(i,i-u)$ and gives at least
\[
 h+M+i+8+ue+\min(iq+r,(i-u)e+s).
\]
If no row name has appeared count the first distinguishing row in $u$, or treat the first pair as after $i$ columns. A first pair after $i$ simple votes on each axis receives the rival row and a row duel, sufficing for $h+P$. Otherwise answer the pair at the pivot, and track the usual pivot, other row and other column with allowances $a,b,c$. Use potential $8(a+c+1)+p(b+1)$, giving pivot replies on simple questions and the rival row on pairs. While $b,c\ge0$ these gain $e,0,t$ above the drops, and $a>c$ keeps the rival-row answers legal. If the rival row disappears first, complete the column duel for at least $ie$ extra above $h+M$. If the other column disappears, with $j$ simple rows in all and $k$ rival pairs, the row duel gives extra at least
\[
 je+kt+(i-k)+\min((i-k)q+r,(i-1-j)e+s)
 \ \ge\ \min(it+r,\,i+(i-1)e+s).
\]
The known-column case above gives at least this last minimum too. Hence the lower bound is $h+M+\min(ie,it+31,i+ie-9)=522+A$. Voluntary nondistinguishing votes cannot lower these bills. The balanced tree attains this bound. This proves the claimed all-order interval and exact tail.

[Checks](../artifacts/campaign56/latermark.json) include literal graph bills through first order three, the sharp one-unit obstruction, and duel replays. The only remaining first orders for the exact maximum are 1 through 8. The next comparison is to carry a third substitution through the downstream feasibility implication first, checking for a nonzero terminal surcharge beyond the paired vote before fitting a large-order witness.
