# The first order is exceptional

[Advance predictions](sixty/choices.md) · [Real-price certificate](sixty/choicescones.cpp) · [Graph and witnesses](sixty/choicescones.py) · [Subdivision](../artifacts/campaign60/choicescones.json) · [Actual fusion coefficients and the paid gate](campaign60_choicescurrent.md)

Keep the [two anonymous games](campaign56_latermark.md), with fresh cells, common flag balance and the downstream mark disclosed or hidden as before. Let the first order be $i$, the second order three and the nonnegative tariffs $p,u,v,d$ have the [LIX meanings](campaign59_jacobichiral.md). A pair costs $p$. Singles cost nine for a row and eight for a column. The first invalid reply adds $4,u,v$ respectively. Before a flag, a valid single row naming the marked row adds $d$. A hidden downstream policy must be common to both marks. Write $h,l$ for the individual downstream minima with two flags, $C(a,b)$ for one tree at those two ceilings, $S,H$ for optimal shown and hidden totals.

The sharp maximum over these real prices is
\[
      g_0=0,\qquad g_1=10,\qquad
      g_i=\frac{28i}{i+3}\quad(i\ge2).
\]
The [old ray](campaign58_choices.md#the-three-substitution-mark-on-a-whole-tariff-ray) gives all lower bounds except at one. Take $(p,u,v,d)=(35,0,10,45)$. The full efficient downstream list is
\[
               (248,293),\quad(264,264),\quad(283,238).
\]
The exact first-order recurrence gives $S=345,H=354$. Thus eight is too small. Even nine fails. At $(45,60,8,50)$ the menu is $(298,349),(320,313),(351,301)$ with $S=410,H=420$. These prices are also checked directly by applying the [original minimax recurrence](fiftythree/_serial.py) once per possible terminal pair, keeping all reactions to the first invalid. At order zero the mark is known.

## A finite two-variable proof obligation

Put $W=\max(9+u,8+v)$, $q=p-9$, $e=d-q$ and $x=d-2p+25$. The following four terminal tests suffice.

1. For $13\le p\le17$ and $d\ge9/4$, $C(\min(h,l)+10,\min(h,l)+10)$.
2. At $p\ge17$ and $0\le d\le q$, $C(h+8,h+8)$.
3. At $p\ge17,x\ge0$, either $C(h+8,h+8)$ or **all** of
\[
 C(h,h+d),\quad W+101\le h,\quad C(h+28-3x,h+28-3x).
\]
4. At $p\ge17,e\ge6,x\le8$ put
\[
     w=\max\{h-\min(8,e-1),\ l-e+1\}.
\]
Require $C(w+10,w+d+9)$. The difference of one between the two additional allowances pays for the exceptional rival branch at first order.

The second coordinate in the definition of $w$ was motivated by a stricter attempted test with nine in place of ten. For instance at $(p,u,v,d)=(49,247/4,3/4,191/4)$ the efficient menu is $(1197,1392)/4$ and $(1260,1232)/4$. The first tree is too expensive for the rival at the stricter allowances if one uses $h-\min(8,e-1)$ alone, the second too expensive for mark zero. The actual unmarked loss there is only two.

### Keeping the first invalid as an independent coordinate

The [graph](fiftythree/_serial.py) has 1,234 vertices at order three. After a flag use the optimal scalar continuation, which has no marked charges. For $p\ge17$ the [earlier constant-price check](campaign59_jacobichiral.md#a-terminal-exclusion-on-a-smaller-region-is-enough) applies. We repeat the comparison on every state at 17 and 500, obtaining 101 and 92 at the one-flag and no-flag initial states. For $13\le p\le17$ a surviving path has at most seven valid pairs and one invalid pair below two flags. After seven valid pairs at most one cell survives by the occurrence count. Every branch price is therefore $a+bp$ with integral $a$ and $0\le b\le8$. All possible changes are at rationals of denominator at most eight. Select the active affine term by exact midpoint comparison on these intervals, merging intervals only on agreement across **all** continuation states. Continuity supplies the endpoints.

Above that first flag, a policy meeting a first ceiling $z$ is governed by three thresholds on
\[
                      z,\qquad z-u,\qquad z-v.
\]
Record the largest bill ignoring $u,v$ on all paths, then separately the largest such bill ending in an invalid first row or first column request. Empty categories are absent. A flag on a pair enters with its actual four premium. These triples characterize feasibility since $u,v\ge0$. At an available query take coordinatewise maxima over all replies. At the controller take a union of lists. Counting the two possibly charged answers as $a,b$, the appropriate terminal contribution is

| Desired test | Mark contribution |
|---|---|
| Individual marks | $ad$ or $bd$ |
| Common equal ceilings | $\max(a,b)d$ |
| Common rival allowance $d$ | $\max(a,b-1)d$ |
| Common rival allowance $d-1$ with $d>1$ | $\max(a,b-1)d+[b>a]$ |

All quantities are now affine or finite minima and maxima of affine terms on the two-dimensional price regions. In the last test the two individual lower obligations use the maximum of their triples less their respective rebates. Split at $e=9$ so even those rebates are affine.

### How to check a whole region at once

Use homogeneous generators $(1,p,d)$ and recession rays $(0,P,D)$. A point strictly inside the cone is their sum, with no division required. The native checker uses two different lists.

* For the input carry affine **lower bounds** on the three thresholds. At a maximum keep a contributing term winning at the interior point. Drop a triple only when another lower triple is no larger on all generators. Inductively every possible policy is bounded below, component by component, by some retained triple throughout this cone.
* For the output keep actual common policies, evaluating each at every generator. On a maximum take the larger value independently at each generator. It is safe here to retain only policies undominated at the interior point because every resulting row is still an attainable upper witness. The same choice of request applies at every generator. After the first invalid the scalar optimum is affine on this cell and can be implemented at the actual prices.

Thus whenever one output row fits an input lower triple plus the stated allowance on every generator, the required implication follows everywhere in their positive span. This uses convexity of the maximum of fixed affine path costs. Testing the numerical flag ceiling simply compares $z-u,z-v$ with $110,109$. When a row covers the interior point but fails at a generator, split at the exact equality of a failing affine bill with its required allowance. Recurse on **both** closed parts. The archive records the split lines, sizes and termination per region. Starting from 16, 1, 1 and 2 cones, the four tests visited 252, 295, 235 and 1,064 cones respectively including internal nodes. Maximum depths were 7, 19, 13 and 24. Every leaf passed. The ceilings were depth 54 and 1,799 visits per test. This is a finite integer comparison. There is no assumption that a few prices or just the corners of a box certify an optimized policy.

## Passing to the two-game price

If $d\le9/4$ take a tree optimal at the cheaper mark. At most four single answers naming one row can be charged, so the loss is at most nine. Otherwise use componentwise monotonicity on all path costs. At $(10,0,0,9/4)$ both optima are 91 and at $(13,0,0,9/4)$ both are 109. For $p\le10$ the cheaper optimum is at least $91p/10$ and pairs throughout cost at most $9p+4$. For $10\le p\le13$ the corresponding bounds are $109p/13$ and $7p+22$ by the [five-valid-pair endgame](campaign58_choices.md#the-three-substitution-mark-on-a-whole-tariff-ray). The first terminal test covers the remaining region to 17. A common tree within ten of both individual minima loses at most ten by retaining the first policy. With fewer flags neither continuation depends on the mark.

Now take $p\ge17$ and $d>9/4$. We have $h\ge116$ by monotonicity from $(17,0,0,2)$. The [LIX flag estimate](campaign59_jacobichiral.md#a-first-flag-bound-at-every-positive-downstream-order) gives $h,l\ge\min(7p+20,W+100)$. Thus $W\ge7p-80$ gives loss at most two by the common $7p+22$ tree. Else $W+101\le h+1$.

Write
\[
 A=(2i+1)p,\qquad P=25i+p+id=A+ix,\qquad R=25i+17+(i+1)d .
\]
We will use the earlier valid-answer bounds with the first invalid paid separately.

* **Balanced first policy.** $C(T,T)$ with $T\ge114$ gives $H\le A+T$. With pairs and no flag the first cost is at most $A$. At the last duel, flagging the pair costs an extra four, a simple vote costs at most nine and a second invalid another nine. Thus one flag fits $A+13$, two fit $A+22$. An earlier flag at $i\ge2$ permits continuing to $2i-1$ valid pairs if needed, then two simple distinctions as [proved previously](campaign59_jacobichiral.md#a-first-flag-bound-at-every-positive-downstream-order). The corresponding excesses are at most $22-p$ with one flag and 22 with two. At $i=1$ flagging the first pair costs $p+4$ plus at most 42 or 51 depending on the remaining flag. Flagging the second pair after a valid first costs $2p+4$ plus 26 or 35, by the [four-cell calculation](campaign59_jacobichiral.md#closing-the-two-unit-gap-by-revealing-a-duel-one-vote-later). These again fit 13 and 22 above $A$. The continuation payments are 101 and 92 respectively, giving 114 in both cases.
* **First pair, then singles.** With valid replies the charge before the terminal is at most $P$ at mark zero. At a rival mark with $k$ wrong rows it is at most $P-d+8-7k-(i-k)d$ for $1\le k\le i$ by the [original valid counts](campaign55_marginal.md#upper-bound-for-all-first-orders). The last three terms sum to at most $[i=1]$. Repeat a flagged simple question. Its initial charge plus 101 fits $h+1$, and the second fits the drop to 92. A flagged first pair followed by simple questions fits $25i+p+122=P+122-id$.
* **Singles first.** The row-first strategy fits $R$ before the terminal, with the same simple-flag bounds.

If $d\le q$, then $S\ge h+\min(P,R)$ by the [first-pair argument](campaign54_fees.md#first-paired-request). The second terminal test gives the matching choices within eight, since $d>1$ covers the rival.

For $d>q$ the [duel lower estimate](campaign55_marginal.md#when-a-pair-is-cheaper-than-a-charged-row) gives
\[
 S\ge h+P-\max(0,L-i,ix),\qquad L\le\min(e,\max(9,x-7)).
\]
The [three-unit common tree](campaign57_choices.md#a-third-substitution-and-a-supplier) gives $H\le h+P+3+[i=1]$. At $i\ge2$ and $ix\le\max(0,9-i)$ the loss is at most ten, below the claimed maximum. Else $S\ge h+A$ and $x>0$. If $C(h+8,h+8)$ holds use the balanced first policy. Otherwise the third terminal test buys $h+P$ by the pair-first policy even with flags, and $A+h+28-3x$ by the balanced policy. The latter ceiling is above 114 because it must exceed $h+8$ here. Hence
\[
 H-S\le\min(ix,28-3x)\le28i/(i+3).
\]

### The exceptional first duel

At $i=1$ and $e\le6$ the previous coarse bound gives loss at most $4+5$. If $x\ge8$ then $S\ge h+A$ and the third test forces $C(h+8,h+8)$ since $28-3x\le4$. It remains to take $e\ge6,x\le8$.

Here the rival bill itself improves the valid lower bound to
\[
                        S\ge\min(P+h,A+h,P+w).
\]
Until the first pair answer singles at the pivot. Completing rows first forces the column duel for $h+R$. With a previous single row, completion of columns still leaves one pivot row vote costing at least $p$ or $9+d$. With no prior row treat the first subsequent row as that first vote, or discard the redundant column before the first pair. A pair after a row but before column completion leaves a column duel when there was no prior column. With one vote on each axis instead give the rival in the same column and require a final row distinction at the pivot. All these branches force at least $h+P$.

On a pair before any row answer at the pivot. With no previous column, a further pair can be answered at the rival in that column, leaving a final row duel. It costs at least $h+p$ after the two pairs. A single row can be answered at the pivot, leaving two column distinctions and forcing $h+P$. The outstanding case has one pivot pair and one pivot column, in either order. The pivot allowance is one, its rival's zero. With both allowances zero the last paid decision after any distinguishing reply costs at least
\[
 Z=\min\{9+\max(h+d,l),p+\max(h,l)\}
   \ge h+p+\min(e,\max(0,l-h)).
\]
In the current duel a row therefore costs at least $9+\max(h+d,Z)$, a pair at least $p+Z$. Both are at least $9+\max(h+d,Z)$ since $x\le8$ gives $2p\ge9+d$. Add the $p+8$ prefix. Since $d=e+p-9$, this gives at least
\[
 P+\max\{h-8,\ h-e+1+\min(e,\max(0,l-h))\}
 \ge P+\min(h,w).
\]
Indeed, if $l-h\ge e$ the second entry already exceeds $h$. Otherwise it is $\max(h,l)-e+1$. Taking the minimum with the earlier branches $P+h,A+h$ proves the claimed lower bound.

If the lower minimum is $P+h$ the coarse upper suffices. For $A+h$ necessarily $x\ge0$, so apply the third terminal test. Either the balanced policy loses at most eight, or the pair-first policy at $h+P+1$ loses at most $x+1\le9$. For $P+w$, use the fourth test. Its rival allowance saves exactly the one unit required by the wrong-row path. The simple flag fits since $w+10\ge h+1$, and the first pair flag fits since $d\ge14$ and $h\ge116$. This gives the claimed ten in the last case.
