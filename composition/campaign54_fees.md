# Campaign LIV · Remembering a marked reply

We retain the [LIII serial model](campaign53_interfaces.md#two-marked-response-games-with-one-invalid-reply-balance) including its rule against valid self-loops. In an anonymous game of order $i$ we must identify a cell. Every valid answer except up to $i$ substitutions reports its row, column or both as requested. The costs are $9,8,p$. Names are assigned by order of disclosure separately on each axis. A flagged invalid consumes one of two shared invalids, with extra charge $u,v,4$ respectively on the first invalid only. While both invalids remain, a valid row-only answer naming the designated row costs an additional $d$. Game one designates row 0. Transfer the mark 0 if the true row was 0 and 1 otherwise. A disclosed mark tells the next game which name is charged. A hidden mark influences prices but the continuation sees only the remaining invalid balance. Costs are never a side channel.

We first take orders $(i,0)$ with $i\ge1$. Write $S$ for the minimax cost with disclosure and $H$ for that with erasure. The second game uses a fresh hidden cell. All charges are nonnegative.

## An all-order calculation

Take $p=16+t$ with $t\ge0$, $0\le d\le7$, and put
$$
X=9+u,\quad Y=8+v,\quad Z=p+4,\qquad X,Y\le Z.
$$
Write $\delta=\min(t,1)$, $A=16+\delta$, $B=25+\delta$, and $K=25i+17+B$. At order zero with no invalids or one left, the prices are $A,B$. With both left, the two potentially efficient downstream pairs, less $B$, are
$$
(D,D),\quad (W,L),\qquad D=\min(Z,\max(Y,1-\delta+X)),\quad
 W=\max(X,Y+d-\delta),\quad L=\max(X,Y-\delta).
$$
Indeed, a pair costs $Z+B$ in the worst case. A column followed by a row costs the larger of $Y+B$ and $8+18+X$. A row followed by a column costs the larger of $X+B$ and $9+16+Y$ plus the reply fee on the latter branch for mark 0. Here a pair replacing the second request cannot improve its invalid price, a valid single-coordinate second reply costs at most 16, and re-asking the known coordinate is forbidden. Comparing the five skeletons gives the displayed pairs. A valid first reply was necessarily truthful in this order-zero game. If $W\le D$ or $L\ge D$ the coordinate minima are jointly attainable, so the loss is zero. Otherwise
$$
L<D<W,\qquad X,Y\le D,\qquad d>\delta .
$$

Suppose first $0\le t\le1$ and the strict inequalities hold. For each of $(h,l)=(D,L),(D,D),(W,L)$ the exact composed value with terminal prices $(B+h,B+l)$ is
$$
V(h,l)=K+\min\left\{h+(i+1)d,\ \max\{Z,\ h+id+t-1,\ \max(l,Y)+t\}\right\}. \tag{1}
$$
In particular $S=V(D,L)$ and $H=\min(V(D,D),V(W,L))$. The placement of the minimum matters. Selecting each coordinate separately is the disclosed value.

### Upper proof

Use a row until the row is unique, then a column until the cell is unique. In a separate policy ask a pair first, then use this same rule. At any invalid on a single-coordinate request repeat it ignoring the flag for identification. A second invalid costs at most nine, covered by the reduction from $B$ to $A$. At the first invalid add $X$ or $Y$ to the valid bill and use the downstream allowance $B$ in place of the two-invalid price. These upper bounds can ignore any fees avoided on later valid replies. After a flagged initial pair, start the first policy with one invalid left, costing at most $K$ beyond the charge $Z$.

If $k$ row-bearing replies contradicted the true row, there are at most $i+1+k$ such replies. By the $(i+1)$st correct one no different row can survive. For a known row and remaining allowance $j$ at most $2j+1$ column answers are necessary, by counting how many replies could be consistent with either of two distinct columns. These are upper bounds for arbitrary anonymous names. Stop at uniqueness if it occurs sooner. After a valid initial pair the remaining column information depends on whether the first row was right.

| Policy or outcome | Maximum valid bill before the reply fees | Maximum number of charged row replies |
| --- | ---: | ---: |
| Rows first | $25i+17-7k$ | $i+1$ |
| Pair first, true row 0 | $25i+p-7k$ | $i$ |
| Pair first, other true row | $25i+p+8-7k$ | $k-1$ |

In the last line $k\ge1$ and the first pair itself received no row fee. If its row was right, count its column once toward $2(i-k)+1$. Otherwise discard that column. Since $d\le7$, the third valid total is at most $25i+p+1$ even with the fees. In the first two lines $h$ covers both $X,Y$. In the third line $\max(l,Y)$ does, since $l\ge X$. This proves the upper bound in (1).

### Three-cell lower bounds

The adversary only needs a subset of the available cells. Keep a distinguished cell $A_0$, a different row in its column $A_1$, and a different column in its row $A_2$. Let the remaining allowances be $a,b,c\ge0$ respectively, with $a\ge c$. Set
$$
T=8a+9b+8c+17 .
$$
A two-cell duel on one coordinate with allowances $a,b$ can force $a+b+1$ distinguishing requests while ending at the first cell. Give $a$ answers naming its rival and $b+1$ naming it, saving the last such answer for last. When the first name has yet to be declared in a fresh equal-budget row duel of positive order, give the desired name once first. A nondistinguishing request can only add cost. Extra cells in the full problem cannot shorten this forced prefix. Once a desired cell is fixed, continue truthfully at that cell if more requests are needed.

1. With both invalids unspent one can force at least $T-1$ in ordinary prices while ending at $A_0$. If $a>c$ and the pivot is in the designated row one can force **at least** $T+(b+1)d$. With zero invalids the ordinary bound still holds. To prove this, answer row and column requests at the pivot, reducing $b$ and $c$ respectively. At $b=0$ a row answer leaves a column duel and gives the full bound. At $c=0$ a column answer leaves a row duel, with slack $a$. A pair when $c\ge1$ receives $A_1$, reducing $a,c$ by one each. Price at least 16 covers this step. At $c=0,a\ge1$ answer the pair with $A_1$ and finish the row duel. This costs at least $16+9(a+b)+(b+1)d$ when designated. At $a=c=0$ answer with $A_0$, paying at least 16 followed by $b$ winning row answers. The last case needs care for the fee. The pair replacing a winning row answer costs at least $9+d$, but there is only one unit of slack in the ordinary bound. We use the fee-enhanced estimate **only for $a>c$**, where this last case is unreachable. The ordinary estimate at equality uses no fee.
2. With one invalid left the adversary forces at least $T+B$ including the order-zero continuation. On rows and columns proceed at the pivot until a duel, obtaining $T$ in ordinary prices, plus $B$ by saving the invalid. If a pair arrives before the duel, flag it. Its price $p$ covers both the potential one-unit shortfall in step 1 and $B-A=9$.
3. With both invalids left and every downstream price at least $B+l$, the same argument gives at least $T+B+l$ when $l\le Z$. Flag the first early pair and apply step 2. One can also force $T+B+Y$ by flagging the first column or pair, answering rows at the pivot until then. If the rows reach a column duel first, flag its first distinguishing request. Symmetrically one can force $T+B+X$ by waiting for a row or pair. A duel after the flag still costs its full ordinary price, and the last invalid can be saved.

All of these adversaries use ordinary honest labels or substitutions at cells with positive remaining allowance for a disagreement. In particular a first anonymous name is fixed by actual disclosure. A distinguished new row cannot be called the first name after a different row has already appeared.

### First paired request

Start with $a=b=c=i$. Until the first pair, use the same row and column on all single-coordinate replies. If either count reaches $i+1$, finish the other duel with true row 0. The cost is at least $K+h+(i+1)d$. Otherwise let $x,y\le i$ be the row and column counts at the first pair. The prefix costs $9x+8y+xd$.

* Flag that pair. Step 2 gives the lower bound $K+Z+xd$.
* Answer the pair at the pivot. If $x,y<i$, the new star has $a=i,b=i-x-1,c=i-y-1$. The fee estimate with $a>c$ gives $K+h+id+t-1$. If $x=i,y<i$, there is just a column duel of length $2i-y$ to force. If $x<i,y=i$, force the row duel of length $2i-x$. The latter gives an extra $i$. If both equal $i$, answer the pair with the other row in the same column, retaining allowances $i-1,0$ for the row duel. This too gives at least the claimed bound.
* To get $K+\max(l,Y)+t$, the flag already suffices when $x>0$, since $d>t$. At $x=0,y=i$ the previous row duel suffices since $i\ge1$ and $h\ge\max(l,Y)$. At $x=0,y<i$ answer the pair at the pivot, then continue with the same column until the next row-bearing request. If the total number of column-only requests reaches $i$, use the previous row duel. Otherwise call the column-only count $j<i$. Give **a different row**, retaining the same column if asked for a pair. With this new row as pivot, the old row as rival and a second column in the new row, the allowances are $i-1,i-1,i-1-j$. The new pivot and its same-row rival contradicted the first pair once, and the rival contradicted the $j$ column replies as well. The original pivot contradicted the switch once. The prefix costs at least $8j+p+9$. Apply step 3 at this new star, choosing the larger bound.

These adversaries agree up to the first paired request. The last alternatives agree through the column-only prefix after the pair. Taking their maximum proves (1).

### Largest gap in this range

Suppose $q=H-S>0$. Then $S$ uses the second branch in (1), and $V(D,D)$ must exceed it via the $D+t$ term. Since $S-K\ge Z$ and $S-K\ge D+id+t-1$, we have $q\le t$ and $q\le1-id$. Similarly $V(W,L)$ must exceed $S$ via $W+id+t-1$. Here $W=Y+d-\delta$ and $S-K\ge Y+t$. Thus $q\le(i+1)d-1-t$. For $t>1$, a strict downstream trade requires $d>1$, so $D+t\le D+id+t-1$. The first two lower bounds and the same upper policies give zero gap without the third lower bound.

In particular, for a common upper cap $R\ge16$ on $p,u,v$ the maximum within the stated range at fixed $d$ is
$$
\max\left(0,\min\left\{((i+1)d-1)/2,\ 1-id,\ R-16\right\}\right).
$$
For any positive $q$ up to that value take $p=16+q,u=10+2q,v=12$. Then $D=20+q$, $W=20+d-q$, $L=20-q$, and (1) gives $S=62+25i+2q$, $H=62+25i+3q$. The peak at an ample cap is $1/(3i+1)$, attained at $d=3/(3i+1)$. This proof works for arbitrary $i$.

## Paired questions at or below 16

There is zero loss for **all** $d,u,v$ when $p\le16$. Here is a separate argument, including tariffs at which sending a pair is cheaper than two separate answers.

For $p\le9$ the immediate pair is efficient under either mark at downstream order zero. Its price is $3p+4$. After choosing a row first, an immediate invalid on the following request and a remaining one-invalid column game cost at least $9+\min(Y,Z)+2\min(p,8)$, sufficient throughout this interval. In column-first order the analogous bound is $8+\min(X,Z)+2p$. For $9\le p\le16$ take $A=p$ and $B=\min(2p,25)$, so $B-A\ge9$. The downstream candidates without subtracting $B$ are
$$
(B+Z,B+Z),\quad
(\max(B+X,25+\min(Y,Z)+d),\max(B+X,25+\min(Y,Z))),
$$
$$
(\max(B+Y,26+X,17+d),\max(B+Y,26+X)),\quad
(\max(B+Y,26+Z),\max(B+Y,26+Z)).
$$
The last is dominated by the immediate pair. Compare both coordinates before discarding anything else. If there is a trade, both $X,Y\le Z$, and the cheapest mark-zero price $B+D$ obeys $\max(X,Y)\le D\le Z$. Choose its tree for both marks. No mark-one price on the chosen tree exceeds $B+D$.

Put $K=25i+17+B$ and define
$$
F_1^*=\min(K,(i+1)p+9i+A+p),\qquad f_0=0,\quad
f_n=\min\{d+f_{n-1},\max(p-9+f_{n-1},Z-D)\},\qquad J_n=9n+B+D+f_n.
$$
The common price, in the trade case, is
$$
S=H=\min\{K+D+(i+1)d,\ \max(Z+F_1^*,(i+1)p+J_i)\}. \tag{2}
$$

### Buying the last $n$ distinctions

After $i+1$ valid pairs each surviving cell must have appeared. The sum of one plus the remaining allowance over the survivors equals $i+1$. Indeed the contribution of each cell is its occurrence count. Every useful single question reduces the sum by at least one, as does a pair. With excess sum $n$ over one, the upper bound $J_n$ follows by choosing between one useful single and a pair. At a first invalid the remaining $n$ distinctions can be made at nine each with downstream allowance $B$ since $B-A\ge9$. For a single the invalid charge is covered by $D$. For a pair its possible additional premium is $Z-D$. At a valid answer spend at most $9+d$ or $p$. This gives exactly the displayed recurrence.

The matching lower bound uses two rows of one column with allowances $0,n-1$, ending in row 0. Answer every row-bearing request at row 0, or flag it and then force a full length-$n$ duel, keeping the last invalid for the continuation. A nondistinguishing column can be ignored in this lower bound. If the pivot allowance is $a$ in place of zero, first give $a$ rival answers at cost at least nine each, then apply $J_n$. Thus the lower bill is $9a+J_n$. These are guarantees using a subset of cells even when others also survive, since until there is only one possible cell in the subset the global game cannot stop.

### Earlier invalids and earlier pairs

As an upper strategy start with pairs. At a flag before completing $i+1$ pairs, one can continue through the full capacity argument at nine per distinction after the pairs. The remaining flag or its downstream use costs at most $p+A$ in total including the last game. Alternatively, after $j\le i$ valid pairs, finish by rows then columns. Counting row errors as in the earlier upper proof bounds ordinary prices including the prefix by $25i+17+j(p-16)$. More explicitly, $k$ initial pairs with wrong row and $e$ further wrong rows allow at most $i+1+k+e-j$ single rows and $2i+1-j-k-2e$ columns. Take zero further columns if the latter expression is negative. Charge $B$ for the continuation and the possible remaining flag. Thus the invalid alternative costs at most $Z+F_1^*$. Without that early invalid, use $J_i$. The original rows-first strategy gives the other term in (2).

Indeed, if the column is still ambiguous for the surviving row, the $j-k$ consistent pairs and every subsequent column answer must fit within twice the remaining allowance $i-k-e$ across the two candidate truths. This gives the stated bound with truncation at zero. With zero columns the total is at most $jp+9(2i+1-j)$. This is bounded by $25i+17+j(p-16)$ since $7(i-j)+8\ge0$.

For a lower bound before the first pair, use $x,y\le i$ truthful single answers on the two axes as in the earlier proof. With zero flags left, ordinary price including the prefix is at least $(i+1)p+9i$. To see this on the star, for $a>c\ge0$ the lower bound with both flags and the downstream game is
$$
J_{b+1}+8(a-c-1)+p(c+1).
$$
For the ordinary-price version replace $J_{b+1}$ by $9(b+1)$. For $b=-1$ use the column duel, since $p\le16$. Otherwise rows and columns are answered at the pivot, and pairs at the other row in the same column. A row is covered since $J_{b+1}-J_b\le9+d$. A column is covered since $p-8\le8$. A pair lowers $a,c$ together. At $c=0$ a column or pair leaves the row duel with lower bound $9a+J_{b+1}$ or $9(a-1)+J_{b+1}$ respectively. These cover the stated estimate with the cost of the last request. In the ordinary-price version when $a=c$ use instead $9b+(a+1)p$. Rows and columns follow at the pivot. A pair receives the rival row until $a=c=0$, when it receives the pivot. The case $b=0$ followed by a row uses $9+8(2a+1)\ge(a+1)p$. This proves the prefix estimate by adding $9x+8y$ to the ordinary bounds at $(i,i-x,i-y)$.

With one flag left, a new pair before either count exceeds $i$ can be flagged immediately, costing at least $(i+1)p+9i+A+p$ with the prefix. Reaching $i+1$ on a single axis instead gives at least $K$ by the opposite duel. This proves $F_1^*$ even after any such truthful prefix, counting the ordinary prefix price.

Finally, with two flags an early pair can be flagged for $Z+F_1^*$. It can instead be answered at the pivot, giving $a=i,b=i-x-1,c=i-y-1$. For $y<i$ add $x(9+d)+8y+p$ to the star bound. Use $f_i-f_{i-x}\le xd$ and $16y\ge py$ to obtain at least $(i+1)p+J_i$. When $y=i,x<i$, use $9i+J_{i-x}$ after the pair. At $x=y=i$ answer the pair at the rival row and use $9(i-1)+J_1$. The last case has slack since $17i\ge pi$ and $f_i\le id$. If rows reach $i+1$ first without a pair, the column duel gives the rows-first bill. If columns reach $i+1$ first with $x>0$, force $9i+J_{i-x+1}$ in the row duel. With the prefix this gives $K+D+i+xd+f_{i-x+1}$. Since $f_n\ge\min(nd,Z-D)$, this either covers the rows-first bill or covers $Z+F_1^*$. It also covers $(i+1)p+J_i$ since $p\le16$ and $f_i\le xd+f_{i-x+1}$. If $x=0$ at the first completed column, wait for the first row-bearing request. A single row names the winning row and reduces to $x=1$. A pair can be flagged for at least $Z+K$ or answered in the winning row followed by $9i+J_i$, covering the two paired bounds. This avoids assigning a rival the first anonymous name.


## Expensive valid rows

Now let $p>16$, $Y\le Z$, and allow all $d$. The column-first downstream candidate has the term $17+d$ in its mark-zero coordinate, as in the two displayed general skeletons above, using $B=25+\delta$. The column-then-pair alternative is dominated since $B\le26$. If a trade is present, $X\le Z$ and $D$, now defined by the actual cheapest mark-zero cost $B+D$, satisfies $\max(X,Y)\le D\le Z$. These follow directly from the skeletons and the presence of the immediate pair. Indeed a row-first mark-one price could fall below $B+X$ only by not using that tree, and the column-first price is at least $26+X$.

For $id\ge1$ and $d\le p-9$ the common price is
$$
K+\min(D+(i+1)d,\max(Z,D+id+t-1)).
$$
The first two lower bounds from the paired-request argument still apply since $p\ge9+d$. In the paired upper strategy the true row 0 costs at most $25i+p+id$ before the continuation. A different true row costs at most $25i+p+8-7k+(k-1)d$ with $1\le k\le i$, again at most $25i+p+id$. Both are covered by the cheapest mark-zero continuation. This uses the actual price $D$, even if the downstream frontier has three entries.

### A one-coordinate contest

For $d>p-9$ define new local symbols
$$
q=p-9,\quad e=d-q,\quad z=Z-D,\quad
r=\min(e,\max(0,z-q)),\quad \ell=\max_{n\ge0,\ n\in\mathbb Z}\min(nq+r,e-9n).
$$
Here $q=7+t$, $0\le z\le q+4$ and $0\le r\le\ell\le e$. Consider a known column. In row 0 the remaining substitution allowance is $a$, and each rival has at most $b$ with $a\ge b\ge0$. Use the continuation priced at most $B+D$ for both marks. The following price is an upper bound even with many rival names. With a single rival of allowance $b$ it is also a lower bound forcing true row 0 or a flag.
$$
B+D+9(a+b+1)+F(a,b),\qquad
F(a,b)=(b+1)q+\min(aq+r,b e+\ell). \tag{3}
$$

To see this, treat every nonzero row answer as one rival. Before either class disappears their counter updates overestimate every individual allowance. After a total of $N$ answers, two distinct rivals have combined remaining allowance at most $2b-N$ in terms of the initial $b$, since at least one of them disagrees with each answer. If row 0 disappears, use at most $a+b+1-N$ more simple rows, free of reply fees, ignoring any impossible designated replies. A first flag on a simple row costs $X\le D$. In all cases after a first flag one can finish within the remaining ordinary row budget plus $B$. For a lower bound with one rival keep row 0 possible and, at a flag, force the full remaining duel. A correct answer with no remaining rival ends the game.

Set $F(a,-1)=-9a$ for that last boundary and $F(-1,b)=0$ for the upper allowance after losing row 0. Subtract the ordinary budget. With $G=F(a,b-1)$ and $J=F(a-1,b)$ the recurrence is
$$
F(a,b)=\min\{\max(d+G,J,0),\max(q+\max(G,J),z)\}.
$$
At $a=0$ a lower proof can omit the rival answer, since its normalized zero cannot increase either maximum. Substitution proves (3). At $a=0$ it gives $(b+1)q+r$. For $b=0$ subtract $q$ and start at $r$. Each further step clips $e-9a$ to the interval between the previous value and that value plus $q$. As long as $e-9a\ge aq+r$ it follows the upper end. At the first crossing the value is the larger of the preceding value and $e-9a$. It stays there thereafter, giving $\min(aq+r,\ell)$. Thus only the floor of $(e-r)/(q+9)$ and its successor are needed in the maximum. Stopping at $n=1$ fails, for example $q=10,e=29,z=0,a=2,b=0$ gives 21, exceeding 20. In the interior, after subtracting $(b+1)q$, the first maximum is $\min(aq+r+e,be+\ell)$ and the second is $\min(aq+r,be+\ell+q)$. The lower proof works for arbitrary $a,b\ge0$ with one rival. Formula (3) is nondecreasing in both allowances.

### The three choices

Under these assumptions the common price is
$$
\max\{K+Z,\ B+D+25i+p+iq+E\},\qquad
E=\min\{ie,\ i+(i-1)e+\ell,\ P_i\},\quad
P_i=\begin{cases}
\max(t+r,1+z-q)& i=1,\\
it+r&i>1.
\end{cases} \tag{4}
$$
After an initial pair, compare the following policies. Every first-pair flag costs at most $K+Z$.

* Finish rows then columns as before, giving $ie$ relative to the second baseline in (4).
* Finish the column with simple questions. With $k$ wrong column votes there are at most $i+k$ further columns after the pair. The row allowances once the column is known are bounded by $a=i-k$, $b=i-k-1$ if the initial column was right, and $a=b=i-k$ otherwise. If $b<0$ the row is already forced. In the other cases $a\le i,b\le i-1$, with the ordinary row price falling by at least nine per extra simple column beyond $i$. Use (3). The worst upper bound at $(i,i-1)$ gives at most $i+(i-1)e+\ell$. An invalid column is covered by $Y\le D$, followed by the same ordinary budget. If the row has already become known, any remaining columns can still be resolved within the column-vote bound.
* Start with $i+1$ pairs, then buy the last $i$ distinctions as in (2). Here $f_i=iq+r$, by the same recurrence. At a first flag after $j\le i$ valid pairs use ordinary rows then columns, costing at most $Z+K+jt$ including the prefix. Its excess over the second baseline is at most $z-q+1-7(i-1)$, nonpositive for $i>1$. This gives the last option.

For a matching lower bound let $x,y$ count initial truthful single answers as before. If no pair has arrived by the first completed row, force $K+D+(i+1)d$. This exceeds both relevant bounds by $d+1-t\ge8$ relative to the rows option and $z\le q+4$ for the flag. If columns finish first, with $x>0$, force (3) on the row duel with $a=i,b=i-x$ after the $x$ charged answers. Its excess above the second baseline is $i+8+xe+\min(iq+r,(i-x)e+\ell)$, sufficient also for the first flag bound. At $x=0$ a first row reduces to $x=1$, and a pair after $i$ or $i+1$ simple columns can be treated as below, discarding the redundant paid column for the latter case.

At an early pair the flag gives $K+Z$. For valid replies, start by answering at the pivot, so $a=i,b=i-1-x,c=i-1-y$. At $x=y=i$ instead use the rival row and a row duel as in (1). The ordinary part of that duel with the already charged $i$ answers suffices for the rows option. For the other cases keep the potential
$$
B+D+8(a+c+1)+p(b+1).
$$
Adding the prefix and initial pair starts at the second baseline plus $xe$. On a row give the pivot, gaining $e$ beyond the potential drop. On a column give the pivot, breaking even. On a pair give the rival in the same column, lowering $a,c$ and gaining $t$. Before a duel $a>c\ge0$ so this reply is possible. If $b$ is exhausted first the remaining column duel realizes the remaining potential, and the total gain is at least $ie$. If $c$ is exhausted first, let $j$ count all charged simple rows including the initial $x$ and let $k$ be the number of rival pair answers. The duel at $a=i-k,b=i-1-j$ now gives total excess
$$
je+kt+(i-k)+\min((i-k)q+r,(i-1-j)e+\ell).
$$
The first branch is at least $it+r$ since $q+1>t$. The second is $i+(i-1)e+\ell+k(t-1)$. For $t\ge1$ it covers the columns option, and for $t<1$ it is at least $it+r$.

Only $i=1,\ k=1$ could require the extra term in $P_1$. This path starts with two successive pair requests. Flagging the second forces at least $p+Z+26+B$. After the first valid pair all cells are possible, its cell with allowance one and every other with zero. A column at this point can get the same answer and leave an 18-unit row duel. A row can get a different answer leaving three cells of allowance zero spanning both rows and columns. With one invalid left they cost at least $17+B$, by either using two singles or flagging a pair. A further pair at the four-cell state can itself be flagged and the ordinary three-cell bound then applies. The second-pair flag therefore forces exactly the needed lower allowance. The extra fourth cell matters even though the earlier valid argument used only three.


## When the first flagged column costs more than a flagged pair

Take $Y=Z+w$ with $w>0$ and $0<t=p-16\le2/3$. Once more the loss is zero for every order. A downstream trade now requires $d>t$, $X<Z$. The immediate pair is optimal at mark 0 with excess $D=Z$ over $B$. Even with disclosure the mark-one price can save at most $t$. Write $E=25i+p$ and normalize by subtracting $E+B+Z$. Put $h=\min(d,p-9)$. The exact normalized price is
$$
\max\{M,N,G-i(1-t)\},\qquad
M=\min(id+w,ih+it),\quad N=1+\min(w,(i-1)t),
\tag{5}
$$
$$
G=\max_{0\le k\le\lfloor i/2\rfloor}\min((p-8)i-pk,\ w+kt).
$$

### Buying pairs until at most two cells remain

Make $i+1$ valid paired requests, unless a flag intervenes. A flag after $j\le i$ valid pairs permits ordinary rows then columns as in (2), costing at most $1+(j-1)t$ on the normalized scale. Use $1+(i-1)t$ uniformly. If there are at least three surviving cells, continue asking pairs. Each additional valid pair removes at least two units of capacity. The excess sum over one is now at most $i-2k$ after $k$ such pairs. At a first flag in this part, finish with single requests at nine per distinction. Since $p\le18$ the resulting ordinary bound beyond the initial pairs is at most $9i$. When only two cells remain the alternatives are simple.

* Different rows can be distinguished at $9+h$ per unit of excess by using rows or pairs. A flag is covered by $Z$, then nine per distinction plus $B$ suffices.
* Cells in the same row can be distinguished at $p$ per unit or at eight per unit plus a possible $w$. Choose once between the two schedules. This costs, including the $k$ extra pairs, at most $8i+G$ beyond the initial $i+1$ pairs.

Stopping with a single cell also satisfies these bounds. This gives
$$
\max\{1+(i-1)t,\ ih+it,\ G-i(1-t)\}
$$
on the normalized scale. When $id\ge1$, the initial-pair then rows policy alternatively costs at most $id+w$, since even a late flagged column adds at most $w$. In using this alternative only the case $d<p-9+t$ is needed. The price bound for $k\ge1$ wrong rows remains valid for any $d$ as in the expensive-row calculation. Since $ih\ge1$ in this regime, the two strategies give the desired upper bound.

For $id<1$, the interesting case is $w<it$, since otherwise the preceding pairs strategy suffices. Here $G\le w+it/2$, so the mixed term cannot dominate one. The initial-pair then rows policy costs at most $1+w$, enough when $w\le(i-1)t$. In the remaining interval change the policy at one observation. If the first $i$ simple rows are all the **same different name** from the row of the first pair, stop the row phase there. A first flag beforehand permits the ordinary continuation without the modification. On any unflagged history outside this branch the eventual other row requires at least two wrong row votes, giving more than enough slack. The original true row still costs at most $id+w$.

On the special branch just one cell of row 0 survives with no allowance. All cells of the other row have allowance $i-1$. Ask pairs until the isolated cell is contradicted or identified. After $j$ confirmations of the isolated cell there are $m=i-j$ stages left. A flag now permits a simple row and at most $2m-1$ columns on the long branch. A reply for row 0 to that simple row can instead be followed by row requests until the isolated cell or the other row is forced. To check the $16m+1$ ordinary bound, if there are $s$ further row-0 replies before the rival reply, pay $9(s+1)+8(2(m-s)-1)\le16m+1$. If there is no rival reply, pay $9m$. Thus the flag price is at most $1+jt$. A valid paired reply eliminating the isolated cell leaves at most $2(m-1)$ columns. The cost is at most $(j+1)t+w$ when $m\ge2$ and $it$ when $m=1$. Since $w<it<1$ these are covered by $1+(i-1)t$. This proves the upper bound also across the narrow switch.

### Separate lower certificates

**The term $M$.** Use the valid first-pair adversary from (1), counting truthful simple rows and columns up to the first pair. After it, answer rows at the pivot, columns at the pivot and pairs in the same column at the rival row. For $d\le p-9$ keep potential $8(a+c+1)+(9+d)(b+1)$, besides the continuation. Each extra pair gains $t$ beyond its drop. If $b$ is exhausted first after $k$ rival pairs, the residual column duel has length at least $i-k$. Flag its first simple column or force all pairs, whichever the policy offers. The extra cost is at least $\min(w,(i-k)(p-8))$, sufficient with the $kt$ already paid. Indeed if a simple column follows some pairs, flagging still covers the remaining ordinary duel including the cost of the flagged request. If $c$ is exhausted first, the row duel adds $i-k$ above the potential, so $kt+i-k\ge it$. When $d>p-9$ apply the potential in (4), now with $r=0$. On column exhaustion both branches of its row-duel estimate cover $it$ since $t\le1$. On row exhaustion all $i$ charged rows have already been paid and the same residual column argument applies. The boundary cases $x=i$ or $y=i$ use the same duels immediately after the initial pair. When both equal $i$ give the rival reply as before. If rows finish before a pair the column duel is at least $i+1$ long. If columns finish before a pair the full row duel gives at least the required $ih+it$ by (3) or by counting winning answers at $9+d$. The first name, if still anonymous, is purchased first at $\min(9+d,p)$.

**The term $N$.** Use a fixed column. Give one row on every row question and the other on every pair. If a pair came first, the pivot is the second row to be named. If a row came first, the pivot is the designated row and its surcharge is already greater than $t$. Before either axis is exhausted, with $x,y,j$ simple rows, simple columns and pairs so far the pivot star has
$$
a=i-j,\quad b=i-x,\quad c=i-j-y .
$$
The paid ordinary prefix plus $T$ equals $25i+17+jt$. This also holds if the pivot name has yet to appear. Flag a column once there has been a row-bearing answer, or a pair when $j=i$. Step 2 of the three-cell argument gives the required bound. Earlier column-only replies can all be truthful. If rows finish first, $a+c+1\ge i-j+1$ column distinctions remain. A flag on a simple column gives the requisite $w$, and a pure pair finish gains at least $(i-j+1)(p-8)$ over ordinary prices, covering the possible discount of $t$ and all missing increments. If a pair instead exhausts the column first, $a=y-1=i-j$ after that pair. The row duel gains $a$ above the ordinary potential and can end in row 0. If only simple columns have appeared, the intact row duel already gives $26i+17$. These alternatives prove $N$.

**The mixed term.** Fix $0\le k\le\lfloor i/2\rfloor$. Use the three-cell star with designated pivot. Give the pivot row on every row request. Flag the first simple column, if any. For pairs give the pivot first, then $k$ copies of the rival in the same column, then $k$ copies of the rival in the same row. Continue at the pivot. As soon as the other row is eliminated continue the remaining column duel at the pivot row. The pivot can absorb the $2k$ disagreements. During the mixed part both rival cells remain possible as long as needed, except that simple rows may eliminate the rival row early. On the last simultaneous elimination, if both rivals have allowance zero and the pivot still has positive allowance, give the same-row rival on the pair to preserve the full column contest.

Use the weaker ordinary potential
$$
U(a,b,c)=8(a+c+1)+(p-8)(b+1),\qquad U(i,i,i)=(i+1)p+8i.
$$
This is a lower bound with one flag available, in addition to $B$, even without the ordering $a\ge c$. Simply answer at the pivot. A pair covers both drops, and rows and columns each cover their own. At a duel the ordinary price suffices. A row in the main game gains $1+d-t>1$ and a rival-row pair gains $t$. The other pairs break even. At a column flag after all $k$ rival-row pairs this gives $U(i,i,i)+w+kt$. Early row exhaustion already pays enough via the simple rows. Before all $k$ gains have been collected, $a\ge c$ and $T-U=(1-t)(b+1)$. Before the first pair, or during the rival-row answers just after that first pair, this term plus the simple-row gains is at least $i(1-t)\ge kt$. Thus an earlier flag also suffices.

With no column, each pair removes at most one unit of the initial $2i+1$ column duel except for the $k$ rival-row replies that remove two. At least $2i+1-k$ pairs are forced. If all three final allowances are zero a last pair identifies the pivot directly. Taking the cheaper of the flag and no-flag bounds and then the maximum over $k$ gives exactly the mixed term. All estimates before a flag use the actual unspent balance.


## Expensive pairs and expensive column flags

Now take $p\ge17$, $Y=Z+w>Z$ and assume there is a trade at order zero. Thus $X<Z$, $d>1$ and the immediate pair attains the best continuation price at mark 0. **There is again zero loss at every order.** Here is a price formula with a proof. In particular it allows the intervening order to be much larger than the tested examples.

Normalize by subtracting $B+Z$, the common bill we can use at either mark. Locally set
$$
r=p-17,\quad q=p-9,\quad h=\min(d,q),\quad A_*=25i+17,\quad E=25i+p,\quad J=18i+9.
$$
Write $F(a,b)=(b+1)d$ for $d\le q$, and use (3) at $z=0$ otherwise. We need the following forms of that contest.

* For any $a,b\ge0$, the two-row lower bound holds with the designated row as pivot. The pivot can absorb $a$ nonpivot answers. One can force the pivot as truth, or a flag. In this application with $z=0$ one may simply stay on valid answers.
* For the upper bound allow the pivot at most $a$, all rivals at most $b$ and **every two rows combined** at most $a+b$. The proof of (3) still applies. Before losing the pivot the two counters overestimate the budgets. After its disappearance use the two-row sum bound, which has fallen at least once per answer. If the pivot is already absent there is no fee. For $d\le q$ use singles. In particular no route needs more than $b+1$ designated answers while a rival survives.
* Raising $a$ by one raises $F$ by at most $h$. Raising $b$ by one raises $F$ by at least $h$ and at most $d$. Also $F(a,b)\le(b+1)d$. Thus one can transfer allowance from $a$ to $b$ for an upper bound. These facts follow directly from the two formulas.

For $1\le m\le i+1$ define the cost of exposing the first $m$ column requests to a flag by
$$
L_m=w+\max(A_*,J+8(m-1)).
$$
The following are sufficient normalized budgets. Their **minimum** is the exact price.

| Policy | Budget |
| --- | --- |
| Rows first | $A_*+(i+1)d+w$ |
| Pair then rows | $E+id+w$ |
| Pairs alone | $P_0=(2i+1)p$ |
| Columns alone until their answer is known | $\max(L_{i+1},26i+17+h+F(i,i-1))$ |
| $i$ columns, pair, finish columns | $\max(w+\max(E,26i+p-9),T_0(i))$ |
| $m$ columns, finish the column with pairs, $1\le m\le i$ | $\max(L_m,P_m,T_0(m),\ldots,T_{m-1}(m))$ |

In the last rows always finish any unresolved rows by the contest. With $j=i+1-m$ the entries are
$$
\begin{aligned}
 P_m&=8m+(2i+1-m)p,\\
 T_0(m)&=8m+jp+9(i+m)+F(m,i-1),\\
 T_k(m)&=8m+(j+k)p+9(i+m-2k)+F(m-k-1,i-k),\qquad 1\le k<m.
\end{aligned} \tag{6}
$$
In the last policy take at least $j$ pairs unless already finished. After $j+k$ pairs with $k\ge m$ simply finish by pairs.

### Sufficient budgets

After a first flag, with one flag left, a valid-only plan can always be run within its ordinary price plus $B$. Split each pair into singles. Its cost was at least 17, and the extra flag costs at most $9=B-(16+\delta)$. If one coordinate is already known, fill in its answer. If two answers together name an impossible cell of the simulated game, choose any supported pair in that game. Every surviving truth disagreed at least once, so the simulated allowances still majorize the actual ones. One can identify names by a permutation on each axis as they arise. No fee remains to distinguish them. Simulated useless requests can be answered without asking them. Thus for flags on pairs or simple rows, $X\le Z$ and the valid upper bounds with a uniform continuation suffice.

For a flagged column after $y$ simple columns use rows then columns. Counting as in (1), with $l$ earlier wrong columns and $e$ further wrong rows, there are at most $i-l+1+e$ rows and $\max(0,2(i-e)+1-y)$ columns. The ordinary total including the prefix is at most $A_*$ when the latter bound is positive. For the other case any two surviving rows initially have allowance sum at most $2i-2\max(0,y-i)$, so the total is at most $8y+J-18\max(0,y-i)$. This proves $L_m$ including the possible late flags in the columns-alone strategy.

For the strategy with $i$ simple columns and a pair, consider a later column flag when $y\ge i$ simple columns and one pair have been answered. Let $l$ count wrong simple columns. If the pair's row was right, there are at most $i-l+e$ more rows and $\max(0,2(i-e)-y)$ columns. If wrong, the corresponding bounds are $i+1-l+e$ and $\max(0,2(i-1-e)+1-y)$. In the second case with $l=0$ the true row by itself fixes the column, since the pair already consumed one disagreement. Thus a positive remaining column requirement gives at most $E$. For the row-only finish there are at most $2i-1$ remaining row requests when $y=i$. Indeed if the simple columns all agreed, the pair's column must have differed for this flag to be offered, and otherwise every cell already lost at least one. When $y>i$ the row cap is $2i-2(y-i)$ by the sum bound and the one pair. This proves the claimed $26i+p-9$ alternative.

For valid prices the first two policies use the counts of (1). The third works by a duel bound for any two cells. Columns alone use at most $i+1+s$ replies with $s$ wrong columns. The fresh first row name is purchased at $9+h$, then use $(i,i-1)$ in the contest. Each wrong column saves at least nine in ordinary row price. In the $i$-columns-then-pair policy with $s$ total wrong column votes, use at most $i+s$ simple columns. With the pair's column correct the two row allowances are bounded by $i-s,i-s-1$. Otherwise $s\ge1$ and both are bounded by $i-s$. Either way their sum has dropped by at least $s$ compared to $2i-1$.

Finally after $j+k$ pairs in (6) at least $k$ of the votes on columns were wrong. For $k>0$ immediately before the last vote another column could still survive, requiring at least $k$ votes away from the eventual truth. For any two rows in the true column the sum of allowances is at most $2i-(j+k)-k$. Each pair costs at least one across the two, and each wrong column vote at least one additional unit. A rival to the first paired row has at most $i-\max(k,1)$, since it disagreed at least with the first pair. Transfer allowance to the rival up to this bound. This proves the contest entries, also when the actual pivot has disappeared or has more than the displayed $a$. From $k=m$ use at most $i-k$ further pairs by the same sum bound. The resulting total is $P_m$.

### Necessary budgets

Let $W_*$ be a sufficient budget with **disclosure**, still subtracting $B+Z$. Suppose it is strictly smaller than each of the first three prices, since otherwise the upper table already wins. The adversary below forces true row 0 or a flag. On a three-cell star with any $a,b,c\ge0$ the ordinary bound $T$ holds with one flag plus $B$, including when $a<c$. Answer at the pivot, since a pair covers the combined drop of 17. On losing one rival finish by the other duel. The adversary can instead focus entirely on the row duel.

Until the first pair, use $x$ simple row replies and $y$ simple column replies, all at the pivot. As long as $x,y\le i$, a column can be flagged for at least $L_{y+1}+xd$ by the two preceding bounds. Thus $L_y\le W_*$ if $y>0$. If columns finish before a pair, the full remaining row duel gives the columns-alone price. At $x=0$ pay the first name at $9+h$ and otherwise use $xd+F(i,i-x)\ge h+F(i,i-1)$. If rows finish first, a column flag on the remaining duel gives the rows-first price, so every distinction there must be by a pair. This costs $P_y+(i+1)(9+d)$, enough for the entire last policy at $m=y$ by (6), or for pairs alone at $y=0$. Hence take the first pair with $x,y\le i$.

Here are three answer patterns after that point. Continue giving the pivot on simple rows. The three cells are the pivot, the other row in its column, and the other column in its row. Count $j'$ pairs so far and keep $x,y$ updated. We specify the pattern for replies to simple columns in each case.

1. **The bound $T_0$.** Give the pivot on the first pair, the other row thereafter, and the pivot on simple columns. The allowances are
   $$
   (i+1-j',i-1-x,i-y-j').
   $$
   A column flag while the star survives costs at least
   $$
   w+xd+\max(E+(j'-1)(p-16),J+8y+qj').
   \tag{7}
   $$
   When the column is fixed, $j'+y=i+1$ and the row duel gives $T_0(y)$ or more, by the slope bound in $b$. If the other row is eliminated first, $x=i$. A simple column on the residual duel would give at least $E+id+w$ by (7)'s first term, using the ordinary column duel. Each paired distinction instead gains $p-8$ above that ordinary cost. There are $2i+2-2j'-y$ such distinctions, enough for $T_0(y)$ since $i+1-j'\ge y+1$ and $F(y,i-1)\le id$. For the simultaneous boundary $x=y=i$ before the first pair, give the other row on that pair and finish by a row duel with allowances $i-1,0$. This also covers $T_0(i)$.
2. **The bound $P_m$.** Keep giving the same row. The first $i$ column-bearing replies name one column, the next $i$ its rival, then the original column wins. Put $l=\max(0,j'+y-i)$ before that last reply. While the star survives the allowances are $(i-l,i-x-j',i-y-j'+l)$. A column flag gives at least
   $$
   w+xd+\max(A_*+rj',J+8y+qj'-9l).
   \tag{8}
   $$
   Once $j'+x\ge i+1$, use the two-column duel alone. A column flag then gives at least $w+8(2i+1)+j'(p-8)+x(9+d)$. With no more than $m$ simple columns throughout, the final price is at least $P_m$.
3. **The bounds $T_k$ with $k\ge1$.** Start with $y=m\ge k+1$ and keep this count fixed. Give the other column in the pivot row for the first $k$ pairs, then the other row in the pivot column. With $l=\min(j',k)$ the allowances are
   $$
   (i-j',i-x-l,i-m-j'+l).
   $$
   A column flag would give at least
   $$
   w+xd+\max(A_*+j'(p-16)-l,J+8m+qj'-9l).
   \tag{9}
   $$
   When the column is fixed the row duel gives $T_k(m)$ by the slope bound since $j'=i+1-m+k$. If the other row is lost first, $x=i+1-l$, the first term of (9) persists on the column duel. It is also at least $w+26i+p-9$ for $p>18$ by $d>1$ and $l\le j'$. Finishing this duel by pairs costs at least $8m+(i+1)p+(i+1-k)(9+d)$ since $j'\le i-m+l$. This covers $T_k(m)$.

All these formulas count the actual prefix. A flag is used only while its request is still legal. If a smaller star has reached a duel, full anonymity can only leave more candidates. The row first named in each pattern is the one required for the lower bound.

To finish, first suppose $W_*<E+w$. Set $m$ to the actual count $y$ before the first pair. By (7)–(9) no simple column can occur subsequently in any of these patterns. The post-star flag bounds give the same conclusion. Thus all entries of the last policy for this $m$ are necessary. If $m=0$ use pattern 2 alone.

Otherwise take $m$ largest in $1,\ldots,i$ with $L_m\le W_*$. Pattern 1 never exceeds $m$ simple columns, by (7). Its $T_0(y)$ is concave in $y$, and its minimum over $0\le y\le m$ is at least $\min(P_0,T_0(m))$. Indeed for $d\le q$ the slope is $-r$, and otherwise $T_0(0)=P_0$. Therefore $W_*\ge T_0(m)$. If $W_*\ge w+\max(E,26i+p-9)$, then $m=i$ and the policy with $i$ columns then a pair suffices. If $W_*\ge L_{i+1}$ and $h\le r$, columns alone suffice. Leave these cases out.

* If $P_m>T_0(m)$ then $h=d<q$ and $9m<i(q-d)$. In this case $W_*<L_{m+1}$, since at $m=i$ the inequality requires $d<r-1$. Pattern 2 keeps $y\le m$. Indeed at $y=m$ before row exhaustion $qj'-9l\ge0$. This is immediate for $q\ge9$ and follows for $q<9$ from $j'\le i$ and $9m<i(q-d)$. After row exhaustion the flag bill still covers $L_{m+1}$ because $7i+(i+1)\min(r,d)\ge8m$. For $r\ge1$ this uses $m\le i$, and for $r<1$ use the same strict inequality on $9m$. Thus $W_*\ge P_m$.
* For $k\ge1$, $T_k(m)-T_0(m)\le k(r-1)-(k-1)h$. Only $r>1$ needs attention. When the first pair was requested at $y=m$, (9) forbids further simple columns. Its second term covers $w+J+8m$ and, for $m=i$, even $w+26i+p-9$. The first term covers $w+E$. This forces all $T_k(m)$.
* If the first pair was requested with $y<m$, pattern 1 in fact keeps $y\le m-1$. In (7) the extra $q>9$ at $y=m-1$ already covers $L_{m+1}$ or, at $m=i$, the excluded $w+26i+p-9$. For $h\ge r-1$, $T_0(m-1)$ or $P_0$ now suffices for every $T_k(m)$. To check the only subtle case $d>q$, write $T_0(y)=P_0-ry+\min(yq,(i-1)(d-q)+\ell)$ with $\ell$ as in (3) at $z=0$. If $T_0(m-1)<P_0$ the minimum has saturated, so $T_0(m-1)=T_0(m)+r$. Otherwise the assumed budget below $P_0$ has already failed.
* Finally for $h<r-1$ we have $h=d$ and $W_*<L_{m+1}$. Pattern 2 keeps $y\le m-1$ as well. At $y=m-1$ its $qj'-9l$ is at least eight, because either $l=0$ or $qj'-9l=(r-1)j'+9(i-m+1)$. After row exhaustion use $\min(r,d)>1$. Hence $W_*\ge P_{m-1}$. The largest extra term is $T_{m-1}(m)$ when $m\ge2$, and $P_{m-1}-T_{m-1}(m)=(i-m)(q-d)+8+2r-2d>0$.

This proves necessity and sufficiency at every contact of the price table. The calculation uses the price of an **available** column question. Counting the columns of the final successful path without testing their earlier flags would miss (7)–(9).


## The short interval below 17

Return to the normalization of (5), subtracting $E+B+Z$. For $2/3<t=p-16<1$, $w=Y-Z>0$ the lower bounds $M,N$ and the two upper strategies there still apply. The proof of the mixed lower bound needs a change. The difference $T-U$ can now be too small to pay for all the rival replies. In fact (5) as an equality can fail.

Put $s=1-t$ and
$$
P=i(2p-25),\qquad
G_m=\max_{0\le k\le\lfloor i/2\rfloor}
 \min\{P-(p-8)m-pk,\ w+kt-is\}.
$$
The exact normalized price under **either** convention is the least of
$$
\max(M,N,G_0),\qquad
\max(i(h+t)+ms,N,w+s,G_m).
\tag{10}
$$
In the second expression allow $1\le m\le i$, $8(m-1)\le7i+8$, only when $w>it,\ id\ge1,\ h=d$. For example at $i=4$, in sixtieths take $p=1013$, $d=54$, $w=420$, $u=0$. The old upper bill is 445. The bills for $m=1,2,3,4$ are $445,442,449,456$. The optimal first two column requests have a measurable effect.

### Paying for a short initial column run

The first expression is precisely the old upper bound after comparing the two policies in (5). For the second, first take $m$ simple columns, then $j=i+1-m$ pairs. A column flag is covered by $w+s$ by the rows-then-columns count giving $L_m$ above. After $j'<j$ pairs, a pair flag allows ordinary rows then columns. With $l$ simple column errors, $a$ paired row errors and $e$ further wrong rows there are at most
$$
i+1-l+a+e-j'\ \text{rows},\qquad \max(0,2i+1-m-j'-a-2e)\ \text{columns}.
$$
This gives an ordinary bill including the prefix of at most $25i+17+j't$ for a positive remaining column requirement. With no remaining columns the bill is at most $18i+9+8m+(p-9)j'$, by the top two row allowances. Both are at most $E+i(h+t)+ms$ since $j'\le i-m$. After the flag all further singles cost at most nine and any last invalid fits into $B$.

After $j+k$ pairs with $k\ge0$, stop if done. For one column finish by rows. For two remaining cells in different rows use rows. For two in the same row choose between columns with a possible flag premium and pairs. In any other case ask another pair. The following counts are enough for every branch.

* When $k<m$ and we have only one column left, the contest bound from (6) applies. It gives at most $E+i(h+t)+ms$ since $T_0(m)$ equals this amount and the extra terms decrease. If we reached a unique column earlier and kept asking pairs, the final column can have fewer than $k$ disagreements. For this reason **finish immediately by rows once a unique column appears after the initial $j$ pairs**. A unique column cannot occur earlier than $j$ pairs, since with at most $i$ replies every fresh name is still possible.
* With two distinct columns any two cells in different columns have combined remaining allowances plus one at most $i-k$. For cells of the same column the corresponding bound is $i+m-2k$ by the $k$ wrong votes against each surviving column. Thus for $k<m$ a two-cell row finish costs at most $(9+h)(i-k)$ if the columns differ. Including the $k$ extra pairs this is at most $9(i+m)+ih$, since $k(p-9-h)\le9m$.
* If still asking pairs at $k=m$, the sum of remaining allowances plus one per cell is at most $i+1-m$. Indeed an active cell contributes its paired reply count plus the simple votes for its column minus $m$. Two distinct columns already deduct at least $m$ from the $i+1$ pairs. Each subsequent valid pair with at least three cells removes at least two units of this sum. Thus from $k=m$ onward the excess over one is at most $i+m-2k$. A row finish again stays within budget, since $p<18$.
* At a pair flag after the initial $j$ pairs and before $k=m$ use the same ordinary count with $j'=j+k\le i$. For the case with no remaining column requirement, use at most $i+m-2k$ rows by the two-cell bounds above, with each row question costing nine. From $k=m$ onward use the excess sum directly, asking any useful singles. These bounds cover the first flag and also flags during a simple row finish, since $X\le Z$.
* On two surviving cells of one row the duel length is at most $i+m-2k$ in both ranges. There are also at most $i-k$ distinctions because the columns differ. A pure pair continuation, including its possible flag followed by singles, gives at most $P-(p-8)m-pk$ after normalization. A column continuation, including its possible premium, gives at most $w+kt-is$, by $8m+(j+k)p+8(i+m-2k)=(i+1)p+8i+kt$. For $k>i/2$ the first bound is already below $i(h+t)$ since $2p-25-p/2<1/2$.

### Why adapting the number of early columns cannot beat (10)

Suppose a disclosed budget $D_*$ falls strictly below (10). From the earlier lower bounds $D_*\ge M,N$ and therefore $G_0>D_*$. In particular $D_*<P$. Since $G_0\le w+it/2-is$, the branch $id+w$ cannot give $M$. Hence
$$
d=h<p-9,\qquad D_*\ge i(d+t),\qquad w>it .
$$
Here $h=p-9$ would give $M=P$. For $i=1$ the only mixed index is zero. Whenever $id<1$ we have $i=1$, and $G_0>D_*$ forces $w>D_*+is$, so no added policy is needed.

If $D_*<w+s$ put $m=0$. Otherwise take $m$ largest with $0\le m\le i$, $8(m-1)\le7i+8$ and $i(d+t)+ms\le D_*$. In either case $G_m>D_*$, so some $k$ satisfies
$$
P-(p-8)m-pk>D_*,\qquad w+kt-is>D_* .
\tag{11}
$$
In particular $9m+pk<i(p-9-d)<7i$, and $m+2k<i$. This also shows that $m+1$ was available under the size restriction whenever a further column must be excluded by price.

Use the mixed answer pattern in (5). Early simple rows and columns get the pivot. Give the pivot on the first pair and the other row in its column on the next $k$ pairs. Until these $k$ gains are collected, the number $y$ of simple columns cannot exceed $m$.

1. If $D_*<w+s$, flag the first simple column. Before any pair the $T$ bound gives $w+s$. After the first pair with no simple rows yet, use the other-row pivot as in the $N$ bound to get $1+w$. With a charged simple row the designated pivot gives at least $w+d$, and after even one additional rival-row pair the ordinary bound gives at least $w+t$. If already in a column duel with all the row answers paid, that duel gives the same conclusion.
2. In the other case, if a simple column raises $y$ to $m+1$, answer it at the pivot, and continue the first pattern of (7) with every later simple column also at the pivot. At column resolution, the row duel with all fees gives $i(d+t)+ys>D_*$. If rows resolve first after the initial pair, all $i$ charged singles have been paid. With $l$ rival-row pairs so far the ordinary column duel costs $id+lt$ on our scale. A simple column flag adds at least $w$, sufficient by (11) since $id>kt$. A pure pair finish adds at least $(i-l+1)(p-8)$ since $y\le i-l-1$ there. This covers $(i-l)t+(m+1)s$. Before any pair a completed column gives $26i+17+(i+1)d$ before normalization by $E$, and a completed row gives the analogous full column duel. These also suffice. For $x=y=i$ before a first pair give the rival as in (7).

After the $k$ gains, a column flag suffices by the $U$ potential of (5) and (11). If simple rows exhausted the rival row sooner, their gains of $1+d-t>1$ already suffice. To preserve the column duel after $y$ early simple columns, give **$k+y$** paired replies in the pivot row at the other column, then the pivot, stopping this prescription as soon as the rival row disappears. Indeed $2k+y<i$. If the rival row lasts that long, its allowance is now at most $i-1-k-y$, the allowance of the same-row rival. Thus it can be eliminated before that rival, or together with it. On a simultaneous last elimination with positive pivot allowance reply at the other column to preserve the duel. All these pairs cover the potential drop. Exactly the $k$ rival-row answers can remove an extra unit from the original two-column duel, so absence of further simple columns forces at least $2i+1-y-k$ pairs. The price is at least the first quantity of (11). This contradiction proves the assertion.

## Consequence for every order

Combining all cases, for anonymous orders $(i,0)$ and any nonnegative tariffs **the sharp maximum advantage of disclosure is $1/(3i+1)$**. A positive gap requires
$$
\frac1{i+1}<d<\frac1i,\qquad 16<p<17.
$$
With a common upper bound $R\ge16$ on $p,u,v$, the fixed-$d$ expression following (1) is exact on the full domain. The policies and lower bounds above prove the assertion without extrapolating the small games. The anonymous names, exactly two shared invalids, no charged self-loop, and the zero second order all matter. The statement concerns the finite response model. It does not assert a chiral factorization theorem.


## Independent checks

The [order-three certificate](fiftyfour/thirdcone.py) uses the LIII anonymous game as a real-linear threshold problem. It rejects a positive gap outside $1/4<d<1/3$ or at $p\le16$, bounds any positive gap by $(4d-1)/2,1-3d,p-16$, and checks the attaining family against all five downstream skeletons. The [result](../artifacts/campaign54/thirdcone.json) has peak $1/10$ at $d=3/10$. Each rejection is a solver result, separate from the hand proof.

The [general replay](../artifacts/campaign54/feereplay.json) covers 46,836 tariff and order combinations through order five, including the equality faces, one-unit neighbors in scaled prices and a peak at every order. A [second sweep](../artifacts/campaign54/columnbets.json) runs 36,651 combinations through order six in the expensive-column region. It includes 130, 150, 61 and six cases at orders three through six where a positive number of early columns beats the zero-column option in (10). The sweeps can overlap. The [C++ comparison](fiftyfour/markeval.cpp) evaluates all terminal choices on the original decision graph. The [tariff formulas](fiftyfour/_tariff.py) and [column prices](fiftyfour/_dear.py) use the downstream order-zero frontier, with no first-game graph. Direct Python game prices on selected regimes and a separate recurrence check of (3) are included. A draft of (3) only maximized over $n=0,1$. The regression with price 21 above caught the error off the balanced stopping states. A draft of the intermediate price used only the old mixed bound or a pure pair finish after buying columns. The example at 442 needs a second choice after those columns. Both drafts have been replaced.

## Three games and two opportunities to remember

Give three games independent true cells and substitution budgets, with a single initial balance of two invalid replies. The inherited mark affects fees in the next game. At each boundary its value is either available to that next policy, or forgotten. A downstream policy has no other record of earlier replies except the shared invalid balance. Past charges and initial identities cannot be used as extra observations.

A hidden boundary requires a pair of bills from **one policy tree**. At a question combine the child pairs by coordinatewise maxima after adding the actual prices for both marks. Discard dominated pairs. At a disclosed boundary take the coordinate minima. Evaluate from the right, choosing a whole last tree for all uses of a hidden last boundary before building the middle frontier. With zero or one invalid left the two prices agree since the fee cannot recur. At the first game evaluate the middle choices with the known initial mark and minimize. The [implementation](fiftyfour/_trinity.py) also checks the two-game specialization against direct composition and a control replenishing the full balance twice.

| Orders | $(p,u,v,d)$ in the indicated units | Unit | Neither | Last only | First only | Both |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 2,1,0 | 65,42,48,3 | $1/4$ | 622 | 622 | 622 | 621 |
| 1,1,0 | 134,84,185,70 | $1/7$ | 1116 | 1109 | 1109 | 1109 |

These are anonymous games. In the first example either exposure in isolation is worthless. In the second, retaining either one already gives the full unit saving. Reversing the orders gives 620 and 1062 in the respective scaled units for all four choices. Resetting the balance gives 849 and 1428, also independent of disclosure in these examples. The [cut records](../artifacts/campaign54/markpairs.json) retain the downstream choices, the resulting middle prices and the bill at the first root for all four regimes.

For the [full small comparison](../artifacts/campaign54/threegames.json) use all 27 triples of orders zero through two on the eight historical and three added prices. Repeat on the two alphabets, with and without fees, with a common and a renewed balance. Across 297 anonymous positive-fee shared-balance cases, 84 benefit from remembering both marks compared with neither. With the columns of the table denoted $H,R,L,S$, the interaction $L+R-H-S$ is positive in six cases and negative in seventeen. There are no such interactions on the tested binary shared-balance cases although six have positive total value. The sign counts are finite comparisons. The two examples suffice to preclude a general additive law for these purchases.
