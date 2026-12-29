# Exactly how much of a closed polygon determines the whole lap

[Prediction](fiftyseven/power.md) · [Earlier window argument](campaign56_twothirds.md) · [Construction](campaign57_thirdphase.md) · [Interval verifier](fiftyseven/windowbound.py) · [Finite cases](../artifacts/campaign57/windowbound.json) · [Tests](../test_composition57_window.py)

Let $n=3p=18h$ with $h\ge2$. A word uses velocities $1,i,-1-i$ denoted $E,N,D$, so closure is exactly $p$ of each letter. Set $d(E)=1,d(N)=-1,d(D)=0$. Supply **the multiset with multiplicities of all cyclic windows** of length $m$ in the readings
\[
           J_i=\sum_{j=0}^{n-1}2^j d_{i+j}.
\]
Order inside a window is retained. The start of the lap is unknown. The least $m$ that always determines the cyclic path up to rotation is
\[
                       \boxed{2p-4}.
\]
This stays sharp when **every** cyclic power of the planar velocities is included. For arbitrary alphabet words without the reading and closure conditions the sharp length on these sizes is $2p$. The proof uses a finite local verification on intervals with at most 94 vertices, independent of the lap length.

## What a legal exchange must preserve

Set $M=2^n-1$, $J_i=R_i-Mu_i$ with $0\le R_i<M$. By [the lift formula](campaign56_twothirds.md#what-the-starting-point-hides) the residue cycle has period $r>1$ and
\[
       b_i=R_i\bmod2,\qquad d_i=b_i+u_i-2u_{i+1},\qquad u_i\in\{0,1\}.
\]
Indeed zero residue is impossible under closure and the only fixed residue is zero. When $b_i=0$ we have $u_i\ge u_{i+1}$, and for $b_i=1$ the inequality reverses. A $D$ occurs exactly at $b_i=u_i$. Summing the digit equation and counting the mismatches gives
\[
            \#\{b_i=0,u_i=1\}=\#\{b_i=1,u_i=0\}=p.                 \tag{1}
\]
Any reconstruction from windows of length at least two obeys the same rules. Every adjacent pair occurs with the given multiplicity, determines the digit, and imposes $2J_{i+1}=J_i+Md_i$. Iteration recovers the stated full sum.

Put $L=m-1$. Use the [successor exchange proof](campaign56_twothirds.md#upper-bound-for-an-arbitrary-alphabet) on directed edges given by the windows, with length-$L$ prefixes and suffixes as vertices. Correct a successor in a single tour by swapping the two successors at a common vertex. This splits the tour. A successor in the desired tour crosses those two parts, so a second swap at a common vertex rejoins them without losing any already correct successor. Repeat. Each move with four distinct cuts changes $ABCD$ to $ADCB$ up to rotation, with $A,C$ going from $U$ to $V$ and $B,D$ returning. Three distinct cuts exchange pieces at the same vertex and are included by taking one piece empty. Consequently it suffices to rule out one move changing the cyclic spelling. Intervening tours need only be legal under the window data. The upper bound requires no power data.

By choosing the start and which tour to call old, take lengths $a\le c$, $b\le d$ and $c\ge d$. One can swap either pair by interchanging tours and rotating by two pieces, and exchange the two roles by rotating by one. Write
\[
 P=a+b,\quad X=c-a,\quad Y=d-b,\quad X+Y=3p-2P .
\]
Here $P>0$. The infinite periodic word $W=(AB)^\infty$ starts with $U$ and has $V$ at $a$ because every legal walk from a vertex spells its known first $L$ letters. For a reading tour $r$ divides $P,X,Y$ by the two repeated starts and $r\mid n$.

If $d\ge n-L$, then $P+c\le L$. Thus $C$ is the prefix of length $c$ of $W$ and $W$ agrees at offsets $a,c$ for a full period, forcing period $X$. This gives $ABC=CBA$ by writing $C=TA$ with $T$ of length $X$ and $TAB=ABT$. If $c\ge n-L$, use the other direction of travel. Hence assume $c,d<n-L$, so $c,d\le L$ for both lengths used here. Both $C,D$ are known segments of $W$. A global period $X$ or $Y$, including a zero shift, makes the exchange trivial.

Write $L=2p-h_0$, $P=p+t$, $c=p-s$, $d=p-u$, so $s\le u$, $t=s+u$. The suffix $U[a:L]$ has period $X$ from the two outward paths. The prefix $U[0:L-b]$ has period $Y$ from the returns. Their overlap of length $L-P$ has both periods. If
\[
                 t+\gcd(X,Y)\ge h_0,                              \tag{2}
\]
then this overlap has length at least $X+Y-\gcd(X,Y)$. It has period $\gcd(X,Y)$ by the interval period lemma. To see the lemma, in an interval of length $X+Y$ the steps $X,-Y$ describe cycles, one per residue modulo that gcd. Removing one consecutive run of gcd many points breaks each cycle in at most one place. A longer interval follows by adjoining one point at a time. Both periods extend the common one from the overlap through the rest of $U$. Since $P+\min(X,Y)\le n/2\le L$, this gives a global period $X$ or $Y$ of $W$.

For **arbitrary words**, take $h_0=1$. Then $c,d\le p$ so $t\ge0$ and (2) applies, giving $m=2p$. The two binary cycles with ones at $0,p-1,2p-1$ and $0,p-1,2p$ need this length. Their two-point counts agree by reflection. No shorter window sees all three and the two oriented gap orders differ.

## Why only three short period cases survive

For the rest set $h_0=5$. Define $g=\gcd(P,X,Y)$, a multiple of $r$ and hence at least two. Regard $W$ on $\mathbb Z/P$. Following the two outward paths as far as the known continuations permit, and then the two returns, gives the following edges of equality
\[
 \begin{array}{ll}
 W_j=W_{j-X} & j\notin I=[-5-2t,-s-t),\\
 W_j=W_{j+Y} & j\notin J=[-5-s,0).
 \end{array}                                                       \tag{3}
\]
Intervals mean consecutive integers reduced modulo $P$. The first set of retained starts runs from $c$ through $L-1$. The second runs from zero through $L-d-1$.

If $|J|\le\gcd(P,Y)$ each cycle of the shift $Y$ loses at most one edge, leaving period $Y$. Otherwise the second row of (3) alone leaves exactly $|J|=5+s$ components. Every edge preserves the residue modulo $g$. **At least two of these residue classes must split**. Indeed a lift constant on each of them gives a trivial exchange. If just one varies, then one mismatch count in (1) is an integer multiple of $n/g$ and the other is that same integer $p$ with one partially filled class, impossible. Here these are classes in the full tour. They agree with the coloring in $W$ because $AB,C,D$ are read at their matching phases modulo $g$ and $AB$ contains a full copy. Thus $5+s\ge g+2$.

We have $s\ge g-3$, $t\ge2s$, $t+g\le4$ by (2). For $g=3$ this leaves only $t=s=0$ since $3\mid p$ and $3\mid P$. Larger $g$ are impossible. For $g=2$, $t$ is even. The possibilities are $-2,0,2$ with $-1\le s\le t/2$.

## The central case $t=0$

Now $P=p$, $X+Y=P$. Counts on each phase are three times those on $W$. For $s=0$ this follows by inspection, and for $s=-1$ the extra initial letter of $C$ cancels the last omitted letter of the return because $W_0=W_Y$ by (3). On each phase modulo $g$ the $Y$ edges are one cycle of length $q=p/g$, step $Y/g$ coprime to $q$.

* For $g=2$, one phase loses just two consecutive starts in its own numbering. Both phases vary. On that phase the ones form a single interval in the cycle order. Its size must be coprime to $q$ since the two removed starts differ by one in phase numbering. But by (1) the two sizes are $p/3$ and $p/6$, each with a common divisor at least two with $p/2$.
* For $g=3$, $J$ contains five starts. The only possible varying phases are the consecutive pair $-5,-4$ modulo three, each with two deleted starts, the other two being $-2,-1$. Both variable phases have the same $b$ by (1), since otherwise each sign would have just one varying class. Their two binary columns in successive triples share the identical two possible change positions in cycle order. They are either equal or complementary. The one-sided inequality between consecutive lifts forbids the latter for two varying columns. Equal columns force half of each to contribute to (1), hence each has $p/6$ ones. This again contradicts coprimality with $q=p/3$.

## The two off-centre cases

Here $g=2$, $P=p\pm2$, $\gcd(P,6)=2$. For the bounded local verification use $W$ as a sequence of real numbers, set $e_j=W_{j-X}-W_j$ and $f_j=W_{j+Y}-W_j$. The two differences commute, so
\[
              e_j-f_j=e_{j+Y}-f_{j-X}.
\]
If both sides vanish everywhere then $W$ has period $X+Y\equiv-3t\bmod P$, giving period two and a trivial exchange. A nonzero value requires
\[
        Y\in\big(I\cup(J-3t)\big)-(I\cup J)\pmod P.               \tag{4}
\]
For $p\ge96$, reduce $Y$ to one of the small even representatives $y$ below. For $t=2$ we have $2\le Y\le P-8$. For $t=-2$ we have $4\le Y\le P+2$. Exclude zero steps modulo $P$.

| $t$ | $s$ | $y$ left by (4) and the bounds |
|---:|---:|---|
|−2|−1|−2, 2, 4, 8|
|2|−1|−8, 2, 4, 6|
|2|0|−10, −8, 2, 4, 6|
|2|1|−10, −8, 2, 4|

The finite argument uses edges with signed steps $y+3t,y$ outside $I,J$ respectively. Put $v=\gcd(y+3t,y)$, either two or six. On the integer interval $[-32,32]$ join their endpoints whenever both lie inside. For every $i\in[-22,22]$, $i$ and $i+v$ are connected with at most one exception in each parity. These exceptions are listed per case in the [receipt](../artifacts/campaign57/windowbound.json). Outside these central starts use the path from 0 to $v$ within $[-10,10]$ without holes, translated to the required start. The path avoids every periodic translate of the holes whenever the start is farther than 22 from zero modulo $P$. The central paths also avoid all other translates since $P\ge94$. This proves the period-$v$ edges on the circle with at most one missing per parity. As $\gcd(P,v)=2$, each cycle remains connected. This forces period two. For $12\le p<96$ the checker joins the edges of (3) directly for all even $X,Y$ in range, again connecting both parities.

This exhausts every exchange. The [matching construction](campaign57_thirdphase.md) shows that the resulting $L+1=2p-4$ cannot be reduced.
