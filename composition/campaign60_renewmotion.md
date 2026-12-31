# LX · Three scalar readings if the gallery can pause, four if it must move

[The fixed-chamber obstruction](campaign60_renewgalleries.md#a-real-obstruction-under-any-number-of-scalar-readings) · [Calculation](sixty/renewmotion.py) · [Actual readings and decision trees](../artifacts/campaign60/renewmotion.json) · [Independent test](../test_composition60_renew.py)

The order-five gallery with perturbation $11/10000$ can reveal its metric sign after exactly **three** scalar measurements and two generator moves in the worst case. The last measurement may need to be made in the *same* chamber as the second. Forcing a move between successive measurements raises the minimum to **four** even with feedback. A fixed sequence instead takes **five** measurements, or **six** if limited to three or four observed positions.

## Contract

Use the [same sign and real tolerance](campaign60_renewgalleries.md#the-common-product) with an unknown starting chamber $h_i$, fixed for the duration of a trial. One probe selects a real unit input row and column of $A,B$ and observes the corresponding entry with an independent error bounded by $\epsilon=10^{-3}$. Require exact identification of the sign for every error history. Normalize all indicated integer input vectors to unit length separately. A physical step multiplies on the right by $S$ or $T$. There is no free label of the occupied chamber. Known movement and feedback from earlier scalar values are the only new resources.

Write $P=ST$ and index alternating words $h_0=I,h_1=S,h_2=ST,\ldots,h_{2m-1}=T$. The multiplication table gives
\[
           h_i h_j=h_{i+(-1)^i j},\qquad
           Y_i^\sigma=(-1)^iD+\sigma t P^i E,
\]
with indices modulo $2m$. A relative position means the accumulated right factor $h_j$, which is known. A generator step changes $j$ by one in either direction. A repeated position is allowed unless the instrument is required to move after each reading. In that last test exactly one step separates consecutive readings. In all tests the first measurement is at the original position.

| Order | $10000t$ | Minimum number of observed positions with arbitrary pilots there | Fewest fixed scalar readings | Fewest adaptive, movement optional | Fewest adaptive, exactly one step between readings |
|---:|---:|---:|---:|---:|---:|
| 5 | 11 | 3 | 5 | 3 | 4 |
| 5 | 31 | 2 | 2 | 2 | 2 |
| 6 | 11 | 2 | 2 | 2 | 2 |
| 6 | 31 | 1 | 1 | 1 | 1 |

The lower bounds on the number of positions still hold when an arbitrary group element can be used to change position. In the first row the triple of adaptive observations has three distinct positions in the worst case. The measured outcome determines whether the price of reaching a new position is worth paying.

## A very narrow angular margin

Focus on the first row. Take chambers $i,j$ of equal parity with opposite signs and $i-j=\pm2\bmod10$. Call these the critical pairs. Write $r=(i+j)/2\bmod 5$. Up to sign their difference is
\[
              t(x-1)P^r E .
\]
There are five possible values of $r$ in each parity. After a relative move $h_a$ they become $r+(-1)^i a\bmod5$. This common shift will matter in the lower bounds.

A tested scalar must have magnitude strictly greater than
\[
          \eta=\frac{2\epsilon}{t(x-1)}=\frac{20x}{11}
\]
on $P^rE$ to separate a critical pair. This is about 2.942. Only $r=1,-1$ can work. At zero the norm is one. At $2,-2$ even the Frobenius norm is only $\sqrt{2+x^2}$. The following three probes will suffice. Each row gives two vectors before normalization.

| Name | First | Second | Use |
|---|---|---|---|
| $V$ | $(1,1)$ | $(1,-1)$ | Locate the surviving pair |
| $W_+$ | $(4,3)$ | $(3,-4)$ | Separate at $r=1$ |
| $W_-$ | $(3,4)$ | $(4,-3)$ | Separate at $r=-1$ |

For $W_+$ at 1 and $W_-$ at $-1$ the absolute value is $(40x+9)/25>\eta$. For $r=1$ the exhaustive integer-height check has exactly one such pair among 576 primitive choices up through height four after normalizing vector signs. There are none among the 256 at height at most three. In particular crossing the threshold with the purchase of one larger coefficient is a real effect, separate from the [two-prime height prices](campaign60_renewgalleries.md#one-installation-for-two-observers).

No one scalar can work at both $1$ and $-1$. Otherwise the sum or the difference of the two values would exceed $2\eta$. The corresponding operator norms are just $x-1$ and $x(2+x)$, each strictly below $2\eta$, since $P+P^{-1}=(x-1)I$, $P-P^{-1}=xD$ and $\|D\|=2+x$. This argument covers all real unit vectors.

## Why a fixed sequence needs five answers

Each fixed reading can cover at most one of the five critical midpoints for a given parity. Five therefore are necessary. Repeat $W_+$ at $I,S,ST,STS,STST$. Each midpoint visits every residue. For any two opposite signs of the same parity the scalar multiplying $P^r E$ has magnitude at least $x-1$, so this is enough. Opposite parities are already separated by their $D$ terms on $W_+$.

For a five-reading optimum let $s_k\in\{1,-1\}$ be the unique successful residue of the $k$th probe and $a_k$ its relative position. Then **both** lists $s_k-a_k$ and $s_k+a_k$ must permute the five residues. Summing them modulo five gives $\sum s_k=0\bmod5$. There are five signs, so they are all identical and the $a_k$ are distinct modulo five. Five probes really need five different positions. With three or four positions the sharp price is six. At each of $I,S,ST$ take both $W$ probes. The sets $\{1,-1\}$ shifted by $0,1,2$ cover all residues, and the same is true with the shifts reversed. The exact check also tests every opposite-sign comparison directly.

## Why feedback cannot win at two positions

Consider four actual histories with the indicated chamber indices and signs,
\[
              A=(6,+),\quad B=(8,-),\quad
              C=(2,+),\quad D'=(4,-).
\]
Every pair among these four middle matrices has operator distance at most $2\epsilon$ at the initial position. For a direct check the critical pairs $AB,CD',AD'$ have midpoints $2,3,0$. The pair $BC$ uses $P^2+P^3=-xI$. The last two use $P-P^2$ or $P^3-P^4$ up to sign and the final $E$. Each squared norm is below $(20/11)^2$, by the two-by-two singular value test in the receipt. Thus every first-position scalar admits one common answer for all four. This follows from intersection of their four closed error intervals, even when queries are chosen adaptively.

Whatever position the receiver chooses next, the midpoints of $AB$ and $CD'$ differ by one. They cannot both land in $\{1,-1\}$. One of these pairs survives every reading at the second position. Revisiting the first position does not help that pair. This proves the three-position lower bound and hence the three-reading lower bound.

There is a stronger obstruction if exactly one generator step is compulsory after every answer. After the common first answer, write the step as $a=1$ or $-1$. At $a=1$ the pairs $AD'$ and $CD'$ need opposite residues $1,-1$ at the second reading. At $a=-1$ use $AD'$ and $AB$. A single scalar cannot serve both requirements. Choose a common second answer on a missed pair. Whichever generator follows, its midpoint must then leave $\{1,-1\}$. Thus three readings with mandatory movement fail, for unrestricted real pilots.

## A decision with a deliberate pause

First measure $V$ at $I$ and $T$ in that order. The exact comparison leaves just the 20 critical pairs as possible nontrivial ambiguities among the 20 labelled histories. To check this by hand, at one parity subtract the known signed baseline. The five scalar coefficients of $t$ before applying the unknown sign are
\[
  0,\ -x(2+x)/2,\ -(2+x)/2,\ (2+x)/2,\ x(2+x)/2 .
\]
At the second position use the cyclic neighbour in the direction determined by parity. Compare the signed pairs of values with threshold $20/11$. The nontrivial coincidences are exactly opposite signs at indices differing by two modulo ten. Opposite parities are separated even at the initial reading. A possible reply cannot leave three histories because one of the signs would have to repeat.

When a pair survives, choose $W_+$ or $W_-$ at one of $I,T,TS$ so that its shifted midpoint is the corresponding residue. The three available offsets are $0,-1,-2$, whose signed translates of $\{1,-1\}$ cover the five residues. The complete [decision tree](../artifacts/campaign60/renewmotion.json) records the choice after each interval intersection. For instance, for histories $(4,-)$ and $(6,+)$ the midpoint is zero and their parity is even. Staying at $T$ supplies $-1$. Moving immediately to either neighbour would fail. If forced to move, use an extra measurement while stepping away and return to $T$ before the deciding measurement. This gives the matching four-reading upper bound. The failed forecast with a prescribed move after every query was a restriction on timing.

In the other two cases that fail at one position, $V$ at $I,S$ works by direct comparison. The last row uses the second off-diagonal entry alone at $I$. All tests use $10^4Y$ in the quadratic integer basis. For a raw row and column $u,v$, a difference $w$ of the scaled readings separates exactly when $w^2>400\|u\|^2\|v\|^2$. The computation compares algebraic numbers exactly. The tree search represents a reply by the surviving interval set. Every feasible set fits inside one obtained at the right endpoint of an interval with smallest centre in the set. It therefore suffices to retain maximal such sets. The independent replay also checks each listed branch by direct matrix multiplication.

This returns a sharper physical question to the pricing experiment. At six, two measurements and one movement suffice to obtain the sign saving at the lower perturbation despite an unknown starting chamber. At five, the more elaborate timing distinction restores an observable bit even though that bit saves no installed products on the old tariff. A natural next comparison charges a noisy or partially reported generator move as well as a scalar error.

## One physical schedule in both reductions and over the reals

[Common probe test](sixty/renewjoint.py) · [Disagreements after every prefix](../artifacts/campaign60/renewjoint.json)

Return exactly these input rows and columns, and **the same right factors**, to both reductions in [the integral chart](campaign60_renewgalleries.md#compare-two-local-answers-in-one-chart). Require the entire starting **matrix** $Y_i^\sigma$ in each experiment. There are 20 possibilities at five and 12 at six after identifying the opposite central lifts at six. In the residue fields use the primitive integer vectors as printed and the common denominator-cleared matrix. Only real readings use unit normalization and nonzero tolerance. No inverse square root is needed in a residue field. The initial gallery order, absolute perturbation and scalar law can be given to the decoder after installing the menu. The decision tree uses this information before interpreting its readings.

For the five fixed measurements with $W_+$ on $I,S,ST,STS,STST$, the table gives the first sufficient prefix on each client.

| Order | $10000t$ | Real | 59 | 61 |
|---:|---:|---:|---:|---:|
| 5 | 11 | 5 | 1 | 2 |
| 5 | 31 | 2 | 1 | 2 |
| 6 | 11 | 2 | 1 | 3 |
| 6 | 31 | 2 | 3 | 2 |

The six measurements using both $W$ probes at $I,T,TS$ also serve all twelve clients. Both upper bounds therefore hold for the common matrix demand. For each experiment the verifier compares every pair of labels requiring different initial matrices. After each measurement it removes separated pairs. For example, among the 190 rival pairs in the first real row, 34, 12, 8, 4 and 0 remain through the five fixed measurements.

For feedback, $V$ at $I,T$ already recovers the full initial matrix on **all eight residue clients and three of the four real ones**. On the remaining real client the twenty surviving pairs have the last comparisons listed above. The receipt gives every successful choice of $W_+$ or $W_-$ on $I,T,TS$ for each of those pairs. A controller can keep a single menu for all clients. If a third reading is compulsory even after success, the solved clients can use any legal one.

Consequently the uniform full-matrix task has the very same sharp prices forced by a single real sign decision at the smaller five-gallery perturbation. Five fixed measurements suffice, six if confined to three or four observed positions, three with feedback and an allowed pause, and four with mandatory movement. Height four suffices and is necessary among normalized integral directions, because lower heights fail on one critical midpoint for every relative position. For that last necessity, at a new position the midpoint can move to $1$ or $-1$. The two associated operators $PE$ and $P^{-1}E$ are related by swapping both coordinates, $E(PE)E=P^{-1}E$, so their height bounds coincide.

This gives a direct two-way test. The common integer pilot question fixes the coefficient height to try in a real walk. The physical movement test then gives a short, shared schedule even for clients that require a whole matrix. A next test is to withhold the chamber step itself. A wrong right factor acts on the entire remainder of the trial, unlike one inaccurate coefficient.
