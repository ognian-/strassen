# A three-period renewal and a fault in an actually compressed list

[Forecast](sixtyone/choices.md#a-full-dimensional-contact-on-the-compressed-triangle) · [Triples](sixtyone/choicestriples.py) and [ranks](../artifacts/campaign61/choicestriples.json) · [Whole grids](sixtyone/choicescells.py) and [checks](../artifacts/campaign61/choicescells.json) · [Contact pulses](sixtyone/choicescontact.py) and [rational words](../artifacts/campaign61/choicescontact.json)

Use the [same renewal contract](campaign60_choicesrot.md). At each fee add clipped increments by ordered rank, sort, then within each unit cell preserve the sum by packing to the endpoints with at most one interior coordinate. Integer budget prices recover those packed offsets. The length and the sum of offsets are supplied. Costs below are numbers of continuous coordinates, at fixed length, over the worst fibre. The loss geometry defines the capacities, with no inference that an arbitrary deletion list is available as a physical rotation.

## Every triple of four

Give four vertices $q$ optional versions each. Charge the worst loss over all triples of vertices. For a holding of size $N$ this is $N$ less the smallest component. Balancing the four sizes minimizes the loss. Thus
\[
 K(j)=j+\lfloor j/3\rfloor,\quad 0\le j\le 3q.
\]
The raw increments are $(2,1,1)$ repeated. At fee $a\in[0,1]$ use the same triple $(H,M,L)$ on every block. The entries are the successive differences of $0,\min(1,2a),\min(2,3a),\min(3,4a)$, so $H\ge M\ge L$, $H-L\le1/2$. This gives a true three-period stagger with two distinct clipping transitions before saturation.

**Upper bound at every multiplicity, exact through ten.** The number of coordinates is at most
\[
 \boxed{3q-1-\lfloor 2q/3\rfloor}.
\]
Indeed **any** this many different positive integer moments of the ordered offsets suffice. The rational histories below force the entire count through $q=10$, even requesting only the price curve after one more common positive fee. An all-size matching lower bound remains open.

### Two inequalities inside a triple

Consecutive gaps within each triple stay at most one. Under a nonincreasing shift within the triple, its three shifted values still have neighboring gaps at most one after sorting. To check global sorting, write these values as $U=u+H,V=v+M,W=w+L$ from the old $u\le v\le w$. Earlier entries are at most $U$, later entries at least $W$. The three corresponding global ranks $x\le y\le z$ lie between the smallest and largest shifted values, with
\[
 x\le U,\quad \min(V,W)\le y\le\max(U,V),\quad z\ge W.
\]
A gap greater than one within these ranks would also separate two of $U,V,W$ by an empty interval of that length, impossible. Packing preserves the bound since across different cells it can only decrease the gap of consecutive ranks.

In addition, with $j=\lfloor u\rfloor$ the following two bounds hold after every packing.
\[
 \tag{I} (v-j-1)_+ +(w-j-1)_+\le \tfrac12+u-j,
 \qquad
 \tag{II} u=j\ \Longrightarrow\ 3(w-j-1)\le \tfrac12+v-j.
\]
In particular $w-u\le3/2$. The extra boundary inequality matters when the bottom two entries share a cell. We give details because a bare width bound can fail under a packing in that cell.

Both hold initially. First suppose that before packing the new three ranks satisfy $x<k+1\le y$, with $k=\lfloor x\rfloor$. We claim
\[
 \tag{*} y+z-2k-2\le\tfrac12+x-k.
\]
If the smallest of $U,V,W$ is $V$ or $W$, then $y\le x+1/2$ and $z\le x+1$, giving the claim. Otherwise $U=x$ and $V,W\ge k+1$ by counting, so $y+z\le V+W$ since all earlier values are at most $U$. The old first entry belongs to $[k-1,k+1)$. For $u\ge k$, $H<1$ implies $M+L=H$ and (I) at $k$ applies. For $u<k$, apply (I) at $k-1$ and use $M+L\le H+1$. This proves (*).

If $x$ is the only one of these ranks in its cell, packing can only raise it, and cannot increase the upper two's sum. Thus (*) proves (I) if the first stays in that cell. If it rises to $k+1$ and the new ranks are $k+1,v',w'$, put $g=v'-k-1,\ h=w'-k-2$. Then $g+h\le1/2$ by (*) and $h\le g$ by the gap bound. This proves (I) and (II) at $k+1$. A first entry fixed at $k$ with both others at least $k+1$ satisfies (II) by (I) and $v'\ge k+1$.

It remains to consider $k\le x\le y<k+1<z$. With $X=x-k,Y=y-k$ put $h=z-k-1$. The upper output cannot exceed $z$. In the lower cell packing gives a first entry at least $k+(X+Y-1)_+$. If that entry equals $k$, the second is at least $k+X+Y$. Thus
\[
 \tag{**} 3h\le\tfrac12+X+Y
\]
suffices for both inequalities. If $V$ or $W$ is smallest, $h\le X$. When $X\le1/2$ this gives (**), and when $X>1/2$ the first entry rises and $h\le X\le1/2+(X+Y-1)$ suffices. Otherwise $U=x$. If $V$ is largest, $h\le Y-1/2$ proves (**). So take $W$ largest, whence $y=V,z=W$. Since $v<k+1$ and the old pair is packed, $u\le k$.

Set $f=u-k,\ g=v-k,\ h_0=w-k-1$. If $u<k$, then $g+h_0\le1/2+f$ by (I) at $k-1$, and $h_0\le g$ by the gap bound. Consequently $3h_0\le1/2+f+g$. For $u=k$ this is just (II). Since $h=h_0+L$, $X+Y=f+g+H+M$, this gives (**) whenever $3L\le H+M$. Otherwise $H=M=1$, and $k-1\le u\le v<k$. Packing forces $u=k-1$, so (II) at $k-1$ yields (**) directly using $L\le1$. If all three shifted ranks lie in one closed unit interval, the bounds after packing are immediate. This completes the induction.

### Separations between triples

Consecutive triple sums differ by at most **seven**. Their shifts agree. The change in their difference is twice the prefix decrease at the shared cut minus the decreases at the two exterior cuts, as in the [triangle argument](campaign59_retirement.md). It suffices to check a strictly positive decrease at the shared cut.

Pick an integer $k$ separating the two old triples. Positive transfer requires a value on the left shifted above $k$ and one on the right shifted below $k+1$. The left triple then has total deficit below $k$ at most $5/2$. Indeed if $W>k$, the others are no more than $3/2$ and one below $k$ by width and the last gap. If $V>k$ the bounds are one and $1/2$, and if $U>k$ both are $1/2$.

On the right use the same letters locally. The total excess above $k+1$ is at most $3/2$. If $U<k+1$ then $u\ge k$ and $H<1$. Apply (I) at $k$ and $M+L=H$. If $V<k+1$ the other two excesses are at most $1/2$ and one, and if $W<k+1$ both are at most $1/2$.

These total bounds still apply to the corresponding three ranks on each side after global sorting and packing. Sorting can only help on the low side of the left triple, since the incoming entries on the right are at least $k$, and analogously for the other side. More explicitly, the deficit of the three ranks is the difference of the deficits on two nested prefixes. Packing preserves deficit sums at integer thresholds on complete cells. The shared cut is in $[k,k+1]$ so all deficit below $k$ remains to its left. Packing can only increase the deficit on the earlier prefix. Reflect this reasoning for right excess. Subtracting the resulting bounds on the two triple sums gives $3+5/2+3/2=7$.

### Why these particular moments suffice

Let $N=3q,\ d=\lfloor2q/3\rfloor$. A nonzero difference annihilated by $N-d$ different moments including the total must have at least $N-d$ sign changes, ignoring zeros, by [positive-node interpolation](campaign60_choicesrot.md#separate-upper-bounds-including-an-omitted-moment). Removing an end triple lacking both internal changes costs at most two changes. Apply induction since the required count falls by at least two. The base $q=1$ is immediate. The induction is on the geometric bounds themselves, which are inherited by sublists of whole triples.

Otherwise each sign change gives a common integer separator for its two ranks in both lists. The interval with closer endpoints is inside the other and packing supplies its integer. Separators at consecutive sign changes strictly increase since each lies strictly between the two corresponding entrywise midpoints. Call the first and last $A,B$. Then $B-A\ge N-d-1$. On the first triple choose the list whose first entry is strictly below $A$. Its next entry is at least $A$ so (I) at $A-1$ bounds the first sum strictly below $3A+3/2$. On the last triple both lists have second entry at least $B-1$, last at least $B$. Indeed the preceding separator cannot be below $B-1$, by the width bound. The first entry of this triple is at least $B-3/2$ by width. Its sum is at least $3B-5/2$. The increase therefore exceeds
\[
               3(N-d-1)-4\ge7(q-1),
\]
a contradiction. The moment map is continuous, with continuous inverse on the compact image at each fixed length. Reconstruct the packed list, update, and measure again.

### Genuine ranks on fixed-length histories

The [rank certificate](sixtyone/choicestriples.py) uses a deterministic sequence of fees strictly between zero and one half. Each shifted entry and each packed sum of residues avoids an integer. In a neighborhood the single interior output of each occupied cell receives the sum of all derivatives in it. All other outputs are constant. Consequently we can propagate a fee column **backwards** by assigning each earlier entry to its final receiving rank. A column adds rates $(2,1,1)$ on those labels. Repeated columns can be discarded. Once all labels agree no further distinct column occurs. The [archive](../artifacts/campaign61/choicestriples.json) records every distinct column and modular rank at 101, as well as seed, length, denominator, fee sum, offsets and the result after the common next fee $1/1000000007$. The last step retains the labels of every interior entry. The open linear rank is therefore at least the displayed value both before and after the read.

| Versions | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fees | 31 | 229 | 175 | 1658 | 2899 | 1657 | 13329 | 6358 | 6259 | 32441 |
| Fixed-sum dimension | 2 | 4 | 6 | 9 | 11 | 13 | 16 | 18 | 20 | 23 |

Indeed the sum is $4q$ times the raw fee sum here, so fixing both costs just one rank. On an open box in a complementary subspace all these histories must be separated by any continuous service. Invariance of domain gives the dimension lower bound. On a given finite grid the rank reasoning is not used. We also [closed the entire normalized orbits](sixtyone/choicescells.py) at one, two and three versions through denominators thirteen, eight and five respectively, verifying both inequalities, spacing and the number of free entries. This stronger quotient check suffices for bounds on individual states at any time and total. Equality of two histories requires separate care about time.


## A swap before the sensor can defeat every choice of erased power

Return to **edge** losses on the triangle at four versions. The eight offsets have exact [fixed-sum dimension six](campaign59_retirement.md#matching-lower-bound-at-every-triangle-multiplicity). Install powers one through seven, allow one omission and keep the total. After a swap of two **answers** one can sort and still decode by [LX](campaign60_choicesrot.md#separate-upper-bounds-including-an-omitted-moment). Instead swap two **inputs**, reveal the swap after sensing and name the omitted exponent.

* All twelve same-parity transpositions are safe for any single omission. The one-dimensional null vector of the remaining seven readings, including the total, alternates strictly on the eight ordered labels. A same-parity swap leaves these signs alternating. Seven changes in order are impossible by the triangle bound.
* Twelve opposite-parity transpositions fail for **every** omitted power. Take any opposite-parity pair other than $(2,3),(4,5),(6,7),(1,8)$ with one-based ranks. The four exceptions are left open. These exclusions label exactly the swaps that preserve opposite signs across all three even cuts.
* The [84 rational pairs](../artifacts/campaign61/choicescontact.json) agree in length, raw fee sum, offset sum and every surviving moment under the same known swap. Their full price curves remain different after a common further fee $1/1000$. Each has 1,789 fees before that step. This is a failure of that compressed observer, independent of how its decoder uses the disclosure.

### How to realize the invisible difference

For the omitted exponent $e$ take at node $i=1,\ldots,8$
\[
 w_i=(-1)^{8-i}\binom7{i-1}[t^e]\prod_{j\ne i}(t-j).
\]
Interpolation gives zero moments through seven except $7!$ at $e$. All signs alternate. Apply the same input transposition to $w$. In the twelve failing cases an even cut has equal signs on its two central entries. Choose the overall sign so both are positive. We want two terminal lists differing by $10^{-11}w$.

A change of the pinned entry supplies the missing freedom. At a given cut prepare a pair of boundary entries exactly at consecutive integers $k,k+1$, with the other six entries interior. On one side keep $k$ fixed and decrease $k+1$ by the prescribed positive difference. On the other increase $k$ by its prescribed difference and keep $k+1$ fixed. The remaining six entries can move to supply their prescribed differences too. Here is the inverse construction, checked by replay rather than assumed local reachability.

Start with 1,759 fees of $1/67$. In units of $1/67$ this gives
\[
 (2438,2492,2548,2613,2680,2713,2789,2835).
\]
Use the [LIX isolated pulses](campaign59_retirement.md#matching-lower-bound-at-every-triangle-multiplicity) once at each cut. In the reference experiment each transfers $1/1000$ to the right, with a common advance. Work modulo that advance. Translate the pair sums so the left incident sum is $-1-B$, where $B=1/500$. Form $(-1,-B)$ there. On the others with sum $2j+1+\alpha$ use $(j+2(\alpha+B)/3,j+1+(\alpha-2B)/3)$. Let $\delta$ be $7/2$ less the adjacent spacing in the sense $\delta=7/2-(y_{i+1}-y_i)$. A final fee $(B+2\delta/3)/3$ brings the incident middle residues to sum one. Packing gives the required $0,1$ modulo a common translation.

For the perturbed lists recover that fee from the lower left coordinate $v=-1+2\eta$. Undo the boundary packing by replacing the first boundary value with $\eta-B$ and the other by the remaining sum. Subtract $2\eta,\eta$ from each pair. The new pair sums compared with the prepared ones determine each transfer from the corresponding prefix difference after subtracting their common mean change. Each other lower coordinate determines its own small offset in place of $B$. The checker turns these into the three pulses and the three releases in descending phase order. Its [lift and replay](sixtyone/choicescontact.py) require strictly positive fees below $1/2$, the indicated target up to a common integer translation, equality of both translations and both totals, the unique changed power and two different packed answers at the next positive fee. Each archive record gives both scales, the integer tails after the common preparation, final offsets and offsets after the extra fee.

Thus the sign test predicts which **direction** the hidden change must point, and the calendar of active constraints realizes it. For a return test, prescribe the swapped difference first on the ternary list at three versions. There are now two forced pins. A successful analogue would have to move those pins jointly on one fee history, since the total and the six active readings leave a two-dimensional kernel. Compare to moving two adjacent **output** labels at the same disclosure time.

### Controls separating false collisions and physical menus

The [small controls](sixtyone/choicescells.py) retain all $4\cdot127$ historical three-key deletion menus, including those with a positive free holding, and compare the zero-free subpopulation exactly to LX. These are separate from the four-vertex capacity experiment. We also [recheck](../artifacts/campaign61/choicescells.json) the prior three-entry thresholds under all six swap-and-surviving-power choices. Of the collisions below threshold, the two at denominator four can only come from the smaller states at total shortfalls 3 and 1 respectively. At denominator eleven the shortfalls are 2 and 13. The larger states are absent on the corresponding time and total fibres. These **three false collisions** are why the equal-length paid words above matter.
