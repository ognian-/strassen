# A ninth rational coordinate by changing one rectangle

[Advance test](sixtyone/pivot.md#retaining-both-independent-identity-outputs) · [Earlier upper and lower bounds](campaign60_batchreturn.md#two-copies-with-a-rational-opposite-side) · [Multiplication check](sixtyone/pivotorbits.py) · [Certificate](../artifacts/campaign61/pivotorbits.json)

Keep either golden list $P$ on the first block and its conjugate on the second, with $M=P H$. Provide **all** entries of
\[
  \sum_{i,j} M_i\otimes\bar M_j\otimes T_{ij}
           =I_7\otimes I_7\otimes I_N
\]
using one rational matrix $T_{ij}$ of rank at most one per position. **Nine** independent output coordinates are possible. With the seven old answers fixed, allowing any orbit-constant matrices on the remaining rectangle gives exactly two more. In particular restricting to scalar purchases there loses nothing under the orbit condition. The unrestricted upper bound from LX is thirty. A [further test](campaign61_pivotsaturated.md) lowers it to 27. This calculation keeps the known side in the golden field.

The [mixed rectangles](campaign61_pivotpacked.md) subsequently give eleven under the unrestricted assumptions.

## How to buy nine

Let $V$ be the five vertices on the opposite pentagon in the order of the [site tables](../artifacts/campaign59/pentagon.json). The two further five-point lists are the bitwise sums of vertices $i,i+1$ and of vertices $i+2,i+4$, indexed by $i\bmod 5$. Call them $E,D$ in that order for known rows. Interchange the names for known columns. Put $G=E\cup D\cup\{0\}$. This order makes the old vertex Walsh reading $1,1,-3,5$ on $V,E,D,0$ in both tests.

On $V\times V$ take the five cyclic matchings $j=i+d$ separately, each with constant coefficient $-1/5$. Take $V\times G$ and $G\times V$ separately, each with coefficient $1/25$. These seven disjoint rational answers are unchanged. The eighth in LX used all of $G\times G$ at $-1/25$. Here are **two disjoint answers on that same rectangle**.

Choose any $m=1,2,3,4$ modulo five. Within each of the four five-square blocks use one coefficient per orbit $j=mi+d$, tabulated in increasing $d$ order starting at zero. A block with a zero-index singleton has a constant coefficient. Divide all numbers in this table by **375**.

| Block | Answer eight | Answer nine |
|---|---|---|
| $E E$ | 0, 0, 15, 15, 15 | 15, 15, 0, 0, 0 |
| $E D$ and $D E$ | 0, 0, 0, 0, 0 | 0, 0, −5, −5, −5 |
| $D D$ | −15, −15, 0, 0, 0 | 0, 0, −10, −10, −10 |
| $E0$ and $0E$ | 6 | 0 |
| $D0$ and $0D$ | −3 | 0 |
| $00$ | 0 | 15 |

Put each weight on the corresponding diagonal unit of its own answer. The script checks all 49-by-49 entries, deleting identically zero rows after verifying the target vanishes there. For each of the two known lists the new supports use 45 and 56 positions, leaving twenty free. On $V\times V$ neither slope two nor three gives the old five single-orbit answers with that coefficient. Slopes one and four do.

The conjugation still matters. For the same embedding twice, take the trace of the known two-dimensional block and divide by $-2a$, where $a=\varphi-1$ on rows or $\varphi$ on columns and $\varphi^2=\varphi+1$. The resulting Walsh readings are the rational four numbers above. The corresponding target is $1/a^2$, which is irrational.

## Why the two new answers are sharp under the stated condition

Ask for identity of size $n$ on the remaining rectangle alone, with an arbitrary rational matrix of rank at most one per orbit. Scale all matrices by 25, writing $A_d,B_d,C_d,F_d$ for blocks $EE,ED,DE,DD$. Write $X,-Y/3,Z$ for the three scaled matrices on $E0,D0,00$. The full equations are equivalent to
\[
\begin{gathered}
  0E=X,\quad 0D=-Y/3,\quad X+Y+Z=I,\\
  B_d=C_d,\qquad A_d-B_d-F_d=I,\\
  \sum_d A_d=6X+Y+2Z,\quad \sum_d B_d=2X-\tfrac43Y-Z.
\end{gathered}
\]
Here $0E$ and $0D$ denote the corresponding scaled matrices. These linear identities hold entry by entry before invoking rank.

To verify completeness, form the 25 orbit sums of $M_i\otimes\bar M_j$ as rational vectors by recording both coefficients in the integral golden basis. The rank modulo seven is fifteen in all eight tests. The displayed equations leave ten scalar freedoms per entry. Indeed there are two free boundary values and the zero-sum changes in the $B,F$ lists. Moving one unit from orbit zero to any other in $B$ changes $A,C$ by the same amount. The corresponding move in $F$ changes $A$. The program checks that all eight moves preserve the entire answer. It checks three representative unit solutions with just one of $X,Y,Z$ equal to one, giving the other two differences in the kernel. Thus these are all solutions over the rationals, by the rank bound.

Rank forces $n\le3$. At three, a sum of three rank-one matrices equal to the identity makes each summand a trace-one projection, by putting their column factors in a basis. Apply this first to $X,Y,Z$ and then to $A_d,-B_d,-F_d$. The first sum of the last line would have trace **five** on the left and **nine** on the right. Thus three are impossible even allowing arbitrary directions instead of disjoint scalar answers.

This is a way of learning an observer from the geometry. The missing weights became a few free boundary directions and two conserved sums, which then determine a price without guessing the directions. A reverse test for the [integral shared turns](campaign61_pivotnormal.md) is to impose the corresponding trace conditions whenever a rank budget is saturated after lifting. Back on the two pentagons remove the orbit condition but retain the same seven purchases, then allow one of the purchased rectangles to be redesigned too. These tests are separate from redesigning both known lists rationally.
