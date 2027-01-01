# The single phase which restores thirteen directions

[Study](campaign63_quartic.md) · [The exact list price](campaign63_quartic_lists.md) · [Small graph and arithmetic checks](sixtythree/quartic_phase.py) · [Ledger](../artifacts/campaign63/quartic_phase.json)

Keep the eleven hyperplanes of the new construction. Write $\zeta=e^{\pi i/4}$. Only the edge $14$ varies, with $\lambda_{14}=\rho\zeta$. At $\rho=1$ the rank is 1094. A single rotation to **any** of $i,-1,-i$ recovers every direction. This section gives a second proof using components of an explicit small graph, records the cost of hiding the rotation and then measures the loss with integral coordinates.

## A graph with at most seven surviving parameters

Fix the last two entries and let the charge of the first six be $j$. For $w=(w_0,\ldots,w_5)$ use the annihilator value $a(w)$. The three measurements at $01$ set every value with $w_0=-w_1$ to zero. On each remaining word write
$$
             A=w_0,\qquad B=-w_1,\qquad C=-A-B.
$$
These are the three different symbols $-1,0,1$. Use the sign of this permutation and change variables by
$$
                    b(w)=\operatorname{sgn}(A,B,C)\,
                             \zeta^{-w_0-w_1}a(w).
$$
For each edge $ik=02,03,04,05,12,13,14$ and each surviving word with $w_i=-w_k$, exactly one other word $w'$ survives in this triple. Indeed the assignment forbidden by $01$ has first value $-w_{1-i}$, so the remaining alternative has first value
$$
                         w'_i=w_{1-i}-w_i,\qquad w'_k=-w'_i .
$$
This operation transposes $A,C$ or $B,C$. The equation on the two words is $a(w')=-\lambda^{w'_i-w_i}a(w)$. Thus **every edge now says equality**, except $14$ which gives a gain $\rho^{w'_1-w_1}$.

Start each connected component at its lexicographically least word and propagate the integer exponent of $\rho$ along a tree, increasing it by the displayed increment on $14$ and by zero on other edges. For each edge subtract the stored endpoint exponent from the new exponent and take the gcd of these differences over the component. If that gcd is $d$, the root value is arbitrary exactly when $\rho^d=1$. This follows by testing every edge after propagation and using Bézout's identity, including $d=0$ for an identically consistent component.

The small enumeration and the remaining $23$ equations follow here. Number components starting at zero in order of their least words. At a triple $w_2=-w_3=1,0,-1$ the three multipliers of the propagated values are $1,\zeta,\zeta^2$. The sign and factor of the change to $b$ are constant on this triple. List each distinct ordered component triple once in the last column. Here $012$ would refer to components $0,1,2$.

| $j$ | Words after $01$ | Component gcds in order | Component triples at $23$ |
|---:|---:|---|---|
| 0 |84|2,1,0|010,212|
| 1 |78|1,0,0,0,1|101,202,040,303|
| 2 |60|2,0,1,0,1,1,0|020,030,131,564|

To reproduce the table, take all six-letter words of the given sum except $w_0=-w_1$. From each unlabelled root use a stack of pending vertices, testing the seven edges in the order displayed above and storing new vertices at first visit. At the end take each word with $w_2=1,w_3=-1$ and read the three component numbers. The [full record](../artifacts/campaign63/quartic_phase.json) includes the root words and the three integer exponents for every such row. For negative charge negate all letters and invert both $\zeta$ and $\rho$.

## How the gain, the sign and the last edge interact

When $\rho=1$ all the components survive propagation. Put $D=1+\zeta^2\ne0$. Each triple of the form $aba$ gives $D b_a+\zeta b_b=0$ on root values. Hence at charge zero exactly one variable remains free, and similarly at charge one. At charge two the first three distinct equations have rank three on four positions. The last, $564$, gives one equation on three further positions. Thus three directions survive. With sector multiplicities $1,2,3,2,1$ this gives
$$
                           2\cdot3+4\cdot1+3\cdot1=13.
$$

For $\rho\ne1$, all components of gcd one vanish. Only the possibility of gcd two at $\rho=-1$ requires care.

* At charge zero the two outer entries of each remaining equation belong to the same component, with **equal exponent** in the displayed propagation. They give a unit phase times $D$ times the root value. This kills both 0 and 2, including at the half turn.
* At charge one the remaining components are 1, 2 and 3. Again the corresponding equal-exponent outer entries kill each.
* At charge two use $020$ first to remove component 0 if necessary. Then $030$ removes 3 and $131$ removes 1. In $564$ only the middle entry survives, killing 6.

This proof even works for arbitrary nonzero complex $\rho\ne1$ as a linear measurement. Only the four stated fourth-root ratios are legal here as the actual geometric cones.

## Hidden context and its price

Use a complex array with the ordered scalar responses on each slice as the data. A receiver asked only to test whether the whole array vanishes needs **no phase label** among the three working choices. For reconstruction **three messages** are necessary and sufficient, even when the sender may inspect the data before naming the context.

Write $P_r$ for the rows at the last edge for one of the three gains and $H$ for the ten other observations. Pick any nonzero $d\in\ker H$, of dimension 19. For the three choices $r,s,t$, solve
$$
             (P_r-P_s)x=P_s d,\qquad
             (P_r-P_t)x=2P_t d.
$$
The equations are solvable independently on every slice. On its middle and last columns the two difference rows have determinant nonzero by the three-point Vandermonde law. Thus $x,x+d,x+2d$ all give precisely the same reported data in their respective settings. This is a sharp communication result for the specified complex linear coordinates. The physical statement about rational Hodge markings uses full rank of the complexification and requires no assertion that these three particular arrays come from rational Betti points.

## Descending the coefficients without descending the hyperplanes

There is a common change for **every** binary cone in the entire classification, including all the simultaneously installed phases. Let $z(v)$ count the zero entries of a balanced word. Multiply column $v$ by $\zeta^{z(v)/2}$. The exponent is integral. On a triple the number of zeros increases by two from the first to the second column, then returns. Dividing the row by the multiplier on the first column gives
$$
          (1,\zeta i^k,\zeta^2 i^{2k})
                   \ \longmapsto\ (1,i^{k+1},i^{2k+1}).
$$
All scalings are units of $\mathcal O=\mathbf Z[\zeta]$. Every matrix of readings is therefore equivalent over $\mathcal O$ to the extension of a **Gaussian integer** matrix. In a separate sector the two inactive entries are fixed, so the common factor from them can be omitted. This argument works for balanced words of any even length.

There is an obstruction to descending further by diagonal recalibration. On the first two columns of phases $0$ and $1$ at the same pair, the ratio of the two ratios is $i$, invariant under all nonzero column and row scalings. Thus for our list any coefficient field after such a change must contain $i$. The minimal field in this sense is exactly $\mathbf Q(i)$. Meanwhile [a hyperplane defined over that field](campaign63_quartic_field.md) cannot even give one of the binary cones. Knowing the abstract observations after calibration and having physical measurements with those constants are separate requirements.

A control uses this change to compute the original-field ranks after **every single deletion** from the [LXII list](campaign62_quartic_linear.md#a-twelve-cone-certificate), in its displayed order. Eliminate on the least word in each row, using ordinary Gaussian integers. Multiply by the previous pivot, subtract the required Gaussian multiple of its row and remove the common integer divisor of all real and imaginary entries. Only nonzero scalars are removed. The ranks are
$$
 1067,\ 1089,\ 1075,\ 1075,\ 1105,\ 1103,\ 1089,\ 1105,\ 1089,\ 1085,\ 1091,\ 1105 .
$$
Each also agrees with the separate reduction at seventeen. Thus the new price eleven requires at least one change beyond deleting an instrument from that list.

## The exact arithmetic price of a working phase

Take the $\mathcal O$-lattice on the 1107 **formal word coordinates**. Measure the quotient by the span of the recorded rows. The graph proof works over every residue field of odd characteristic. The three phases on $01$ remain distinct, all prescribed fourth roots keep their orders and $1+\zeta^2$ remains nonzero. The gcd test uses only propagation by units. Thus all elementary divisors of the finite quotient are at $\pi=1-\zeta$, the unique prime above two. The shifted polynomial of $\zeta$ is Eisenstein at two, so $2$ equals a unit times $\pi^4$ and the residue field is $\mathbf F_2$. In particular $1+i$ has valuation two. Descent to the Gaussian matrix proves in advance that only even valuations can occur.

The table gives multiplicities at the displayed valuations, including unit pivots at zero. Length is $\log_2$ of the quotient order in these coordinates.

| Phases at $14$ | 0 | 2 | 4 | 6 | 8 | Length |
|---|---:|---:|---:|---:|---:|---:|
| $1$ or $3$ | 972 | 23 | 31 | 77 | 4 | 664 |
| $2$ | 972 | 14 | 22 | 90 | 9 | 728 |
| $0,1,2$ together | 972 | 41 | 40 | 54 | 0 | 566 |

The final row includes the effect of all four phases even integrally. Indeed for any slice the sum of the four rows weighted by $i^k$ is zero and each weight is a unit. The half turn costs **64 additional binary digits of index** relative to the quarter turns. Ordinary rank and even the first residue rank miss the difference. A common scalar for integral reconstruction in each of the single working settings has to be divisible by $\pi^8$, and this suffices. For the last row the exponent is six. If the multiplier is required to be a positive rational integer the least choice is four in both cases. Counting index and pricing an inverse therefore lead to distinct decisions.

For the direct check, [the producer](sixtythree/quartic_phase.py) works modulo $\pi^{24}$, or modulo 64 on each of the four integer coordinates. The sum of the coordinates is odd exactly for a unit pivot. Cancel each pivot column from all lower rows, including earlier rows deferred for lack of a unit. Multiplying a pending row by a unit before the subtraction avoids choosing an inverse. After recording these pivot counts the residual entries are all divisible by $\pi$. Divide each by multiplying its representative by $(1+\zeta+\zeta^2+\zeta^3)/2$ before reducing. This loses just one power of $\pi$ of precision. The count at the next stage is the multiplicity at the next valuation, by splitting off the unit block at each step. The maximal valuation is eight, well below the precision, and all 1107 pivots are accounted for.

An [independent test](../test_composition63_quartic_phase.py) expands the Gaussian rows in the two integer coordinates, using also every row multiplied by $i$. It computes binary elementary divisors modulo sixteen, first on this matrix and then with a common multiplier $1+i$. A Gaussian factor $(1+i)^d$ gives binary valuations $\lfloor d/2\rfloor,\lceil d/2\rceil$ by $(1+i)^2=2i$ and the determinant two of multiplication by $1+i$. The extra multiplier tests $d+1$ instead. Both histograms together recover the Gaussian counts. In fact the two cumulative counts at binary level $r$ are respectively twice the count through $2r$ plus the count at $2r+1$, and twice the count through $2r-1$ plus the count at $2r$. They determine the multiplicities successively from zero upward. This verifies every charge separately, including the negative charges.

Neither coordinate lattice used for this arithmetic experiment is automatically the integral primitive Betti lattice. For an actual topological index the [two-vertex calculation](campaign63_quartic_glue.md) compares homology groups directly.
