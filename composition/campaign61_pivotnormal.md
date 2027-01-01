# Ten integral purchases without either normal

[Question](sixtyone/pivot.md) · [Earlier rational nine and integral ten](campaign60_lieproducts.md#nine-rational-products-when-three-axes-are-inactive) · [Verification](sixtyone/pivotnormal.py) · [Small certificate](../artifacts/campaign61/pivotnormal.json)

**The three shared turns cost ten extra scalar products over the integers. Already modulo four, nine are impossible.** The same conclusion holds over $\mathbb Z_{(2)}$. This resolves the [gap in LX](campaign60_lieproducts.md#an-integral-obstruction-to-the-nine-term-method). The two cycles may have unrelated diagonal corrections, and every purchased product may mix both cycles. No common normal or prescribed factorization is assumed.

Keep all eight coordinate products. Require three common outputs $J,K,-JK$ on the two quaternion cycles of the installed octonion representation. Linear readout of purchased products permits adding arbitrary diagonal corrections to all three matrices first. We allow unrestricted corrections in the working ring. The [integral ten](sixty/lieproducts.py) and [rational nine](sixty/lienine.py) are checked again against the signed eight-dimensional targets. The latter uses final divisors $1680,2520,5040$. This proof shows that **every** rational nine requires division at two somewhere, even on redesigning the full list and all the readouts.

## A necessary two-layer test per cycle

Use the signed basis of [LX](campaign60_lieproducts.md#2-public-calibration-and-two-request-prices) on each four-cycle. Write $A,B,C$ for the three completed matrices. Their skew parts have upper triangular entries
\[
 A_{12}=A_{34}=1,\quad B_{13}=1,\ B_{24}=-1,\quad C_{14}=C_{23}=1
\]
with opposite entries below and all other off-diagonals zero. Form the twelve-square block matrix
\[
 F=\begin{pmatrix}0&A&B\\-A&0&C\\-B&-C&0\end{pmatrix}.
\]
For the full eight coordinates the analogous matrix is a direct sum of the two $F$'s up to permutations. Each purchased product contributes a dyad tensored with a three-square alternating matrix. Its image modulo four has at most two generators. Indeed an entry that is a unit gives a two-coordinate pivot with zero remaining Schur complement. If all entries are even, divide the entries by two before the pivot and rescale afterwards, or take the zero matrix. Consequently nine purchases allow at most eighteen generators in total. Generator counts add on a direct sum by taking image modulo twice the image.

Write $r$ for the rank of $F$ modulo two. Since this reduction is symmetric, choose the same binary kernel basis $K$ on the left and right, using zero-one lifts as columns. The exact generator count modulo four is
\[
                  r+\operatorname{rank}_{2} W,
 \qquad W=K^\top F K/2\bmod 2 .
\]
Extend the kernel columns on both sides to bases. The leading rank-$r$ block is invertible, the off-block couplings to the kernel are even, and eliminating those couplings changes the remaining block by zero modulo four. Its entries are $2W$. This also explains why using only the binary rank loses the obstruction.

Enumerate the $2^{12}$ parity choices for the diagonals. Number them by concatenating the three four-bit words, first coordinate least significant, $A$ low and $C$ high. The [certificate](../artifacts/campaign61/pivotnormal.json) gives the following totals.

| $r$ | 6 | 8 | 10 | 12 |
|---|---:|---:|---:|---:|
| Parity choices | 1 | 159 | 2,432 | 1,504 |

Changing a diagonal lift by two changes $W$ by an alternating form. Thus $u^\top W u$ is known before choosing those lifts. At $r=8$ the kernel is four-dimensional. For the generator count to be at most nine this quadratic function must vanish or be a product of two linear forms. The number of ones on its sixteen arguments and the rank of its polar form must therefore be $(0,0),(8,0)$ or $(4,2)$. The complete frequencies are

| Ones, polar rank | 8, 0 | 8, 2 | 12, 2 | 6, 4 | 10, 4 |
|---|---:|---:|---:|---:|---:|
| Cases | 13 | 92 | 18 | 12 | 24 |

For each of those thirteen candidates the minimum rank of $W$ is one. At $r=6$, the all-ones correction 4095, the possible $W$ form an affine set of size 512. Their ranks $3,4,5,6$ occur $8,32,296,176$ times. To reproduce the finite check, initialize $W$ from the signed zero-one diagonal representatives. For each of the twelve diagonal places let $p,q$ be the two rows of $K$ it couples. Close the set of matrices under adding $p^\top q+q^\top p$. Count the ranks of the resulting binary matrices.

Thus every cycle needs at least **nine generators**. Both must attain nine in any purported solution. Only 4095 and
\[
               0,3,12,15,80,160,240,255,1536,2304,3840,3855,4080
\]
can remain.

## The other cycle is forced by the first

Now work modulo two. Sum the matrix ranks over the seven nonzero triples of output coefficients. Each dyad contributes a linear form, nonzero at most four times. Hence the sum over both cycles is at most 36. Each of the thirteen patterns just listed already contributes at least twenty, by adding its seven four-square ranks. Thus one cycle must be 4095. This recovers exactly the missing hypothesis on **one** cycle at the binary level.

For that cycle the three matrices act by multiplication by $a,b,a+b+ab$ in $\mathbb F_2[a,b]/(a^2,b^2)$, from the two matching translations $1+a,1+b$. Drop the common zero input and unused output and write $x,y,z$ for the coefficients of $a,b,ab$. Its pencil is
\[
 \begin{pmatrix}x&0&0\\ y&0&0\\ z&y&x\end{pmatrix}.
\]
If both cycles are 4095, eliminate the four independent leading rows against four terms as in [LX](campaign60_lieproducts.md#an-integral-obstruction-to-the-nine-term-method). Subtracting them from the two remaining rows leaves six independent columns of linear forms, first by the $z$ coefficients and then by $x,y$. So ten terms are necessary.

It remains to exclude precisely one 4095. Eliminate its two leading rows against two terms. Indeed their row vectors of linear forms are independent, so two terms have independent projected left factors. Subtract suitable combinations of these two rows from the other rows to kill those terms there. On the surviving last row absorb the added $x,y$ into a change of input variables. For inputs $u\in\mathbb F_2^4$ on the second cycle and $a_0,b_0,c_0$ on the first, the responses left to be supplied by at most seven terms now read
\[
 \begin{pmatrix}
 a_0z+b_0x+c_0y\\
 x(Au+a_0p)+y(Bu+a_0q)+z(A+B+C)u
 \end{pmatrix},
 \qquad p,q\in\mathbb F_2^4 .
\]
Here $A,B,C$ refer to the second cycle, with coefficient change $(x+z,y+z,z)$. All seven input directions are independent as columns of linear forms. The first row recovers $a_0,b_0,c_0$, and each of the thirteen other patterns has an invertible linear combination. Therefore seven remaining terms would have independent right factors. Evaluating at their dual basis requires **seven independent inputs** on which the response as a matrix of linear forms has rank at most one.

In fact they span at most **five**. This last finite test can be done without searching over dyads.

1. For $a_0=0$ include both pure $b_0,c_0$ directions and all $u$ on which $Au,Bu,(A+B+C)u$ span at most a line. This may enlarge the span, which is safe for the bound.
2. For $a_0=1$, put $w=(A+B+C)u$. A rank-one response requires $p=Au+b_0w,\ q=Bu+c_0w$. For each of the sixteen $u$ and four pairs $b_0,c_0$, put this input in the bin $(p,q)$.
3. Compute the binary rank of each of the 256 bins together with step one. The maximum is five for every one of the thirteen patterns. For example pattern 0 has 206 bins of rank three, 47 of rank four and three of rank five. The [full list](../artifacts/campaign61/pivotnormal.json) also records every invertible-combination check.

This contradiction is for the same three shared outputs throughout. Requiring six independent cycle outputs already forces ten rationally. The distinction between nine and ten here comes from the coefficient ring even while keeping the demand fixed.

## Return test

The first projection suggests a family of candidate contexts. The first carry then imposes a quadratic function on the discarded kernel, which forces the actual context on the other cycle through the shared rank budget. A prospective transfer to the rational Walsh rectangles is to inspect their kernel pairings before searching lifts at the first prime of bad reduction. Conversely the Walsh support experiment suggests weakening a single shared turn to a scalar entry and repeating the two-layer calculation. Keep an unmodified nine-product rational readout as control. This proof forces a failure of complete recovery and does not determine the least support whose loss repairs it.
