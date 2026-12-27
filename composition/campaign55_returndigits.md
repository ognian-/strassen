# One log multiplier recovers every switch after the integer part is lost

[Prediction](fiftyfive/return_digits.md) · [Code](fiftyfive/returndigits.py) · [Evidence](../artifacts/campaign55/returndigits.json) · [Independent checks](../test_composition55_returndigits.py)

For displacement $v$ and supplied positive mark $p$ use the [wave gain](campaign55_pairedstrips.md) $a=2^{\Re(vp^{i\gamma})}$. The product $M$ over a lap is the multiplier in the moving chart at the specified periodic point. Its real logarithm to base two is $\Re W$ for the [marked sum](campaign55_ulamsigns.md). Rotating every phase by a quarter turn gives $-\Im W$. Thus two such logs give the exact marked power after normalization. Conversely a half turn of just departure B in switch $j$ at zero frequency gives $\log_2 M=-2(1+s_j)$. This reads the same sign as the selected winding. Neither statement involves a complex continuation of the logarithm.

Here is a different result with **one** real reading. Control the marks, lose every whole power of two in the gain, and keep only the fractional part of a calibrated log. At any length $k$, **exactly $k$ bits suffice** for all $2^k$ switch orders. This is optimal, with an exact circular error threshold. Within the stated marked family, all schemes attaining the full grid of answers eventually need Boolean interactions of degree at least $k-6$ in both directions. The reading is additive before taking digits.

## Fixed physical path and changing marks

Use the closed chronological steps
\[
 1,\quad 1+s_j+2i,\quad 1-s_j-2i,\quad 1
 \qquad(0\le j<k)
\]
followed by $-4k$. Write $s_j=2b_j-1$. Use signs as the unknowns. Give the middle two departures marks $2^j$ and $2^{j+1}$ and every other departure mark one. Use the same frequency $\gamma=\arccos(1/4)/\log 2$ for all sizes. The observable is
\[
 X=\log_2 M-\log_2 M_- \pmod 1,\qquad
 X=\sum_j 2 b_j(C_j-C_{j+1})\pmod1,\quad C_j=\cos(j\arccos(1/4)).
\]
Here $M_-$ is the computed all-minus reference on the same marks. It removes the fixed steps and both vertical components. This calibration assumes known assignments, frequency and compass. It costs a reference reading if the common offset must be measured. Only the difference modulo one is needed. The design uses chosen marks, including repeated ones. It does not assert that a given integer list, an unmarked winding or a zeta ordinate has this property. The local entire maps in the linked study can use these gains with the same prescribed jets through seven at every integer.

Put $u_j=2^{j+1} C_j$. Then $u_0=2$, $u_1=1$ and $u_{j+1}=u_j-4u_{j-1}$. Every positive-index numerator is odd. Hence the coefficient of $b_j$ in $2^k X$ is
$2^{k-j-1}(2u_j-u_{j+1})$ with odd parenthesis. Take the parity to read $b_{k-1}$, subtract its **whole** coefficient times that bit, divide by two, and repeat. The circular grid is exactly $\{0,1,\ldots,2^k-1\}/2^k$. An unknown integer offset in the log is immaterial. The clock labelled by 1 and 2 in the separate full-period experiment instead makes the uncalibrated sum zero at every frequency. Holding every displacement fixed and setting the two marks in one block equal loses precisely that switch when all other marks are as above.

## Reverse classification

Allow **any** two exponents $a,c$ from zero through $k$ in each pair. The coefficient is zero for equal exponents. Otherwise its denominator in lowest terms is $2^t$ for $t=\max(a,c)$. The map fills the whole grid if and only if the $k$ pairs supply the $k$ different positive maxima and have unequal endpoints.

Sufficiency follows by the same subtraction. For necessity, let the bits be fair and independent. If the grid is full, its Fourier sum at each frequency $2^{h-1}$ for $1\le h\le k$ vanishes. The expectation factors over bits. A factor can vanish only for a coefficient of denominator $2^h$, since its phase must be $-1$. This requires all $k$ denominators. The number of ordered assignments is $k!\prod_{t=1}^k 2t=2^k(k!)^2$. The archive checks all choices through $k=4$, including 9,216 successes among 390,625 assignments at four.

## Why the binary inverse needs carries

Write the full-grid map on numerators as $Y=\sum_{i=0}^{k-1}2^i w_i x_i\bmod 2^k$ in increasing order of valuation. All $w_i$ are odd. Use the ordinary binary digits of $Y$. Both the map and its inverse are triangular in this ordering. We measure the maximum degree of the multilinear polynomials of their bits over $\mathbb F_2$.

Retain a tail of $t$ places by fixing the first $k-t$ input bits to zero and dividing the output by $2^{k-t}$. The inverse restricts the same way. Relabel these $t$ places starting at zero. Write $w=w_0$ in this restriction. For $1\le v\le t-2$ suppose $w\equiv1\bmod 2^v$. In both directions the coefficient in the top output bit on the variables
\[
                     0,\ v,\ v+1,\ldots,t-2
\]
is bit $v$ of $w$.

* Forward, fix the other bits at zero. Varying positions $v$ through $t-2$ takes the sum once through the multiples of $2^v$ modulo $2^{t-1}$. Each has some lift to $t$ places. Toggling position zero adds $w$. The number of top-bit changes modulo two is $\lfloor w/2^v\rfloor\bmod 2$, since a full crossing flips an even total number of top bits, and the partial crossing flips just the last residues. Summing over the subcube reads the stated coefficient.
* Backward, vary the same positions of $Y$, holding the top bit at zero. Its bottom $v$ bits are either zero or one as a number. They force input bits below $v$ to be zero except for the corresponding bit zero, by $w\equiv1\bmod2^v$. For either setting, the middle input bits run over **every** assignment once. Pair answers by those middle input bits. The top input bit cancels the top bit of the partial sum. Toggling the low input now adds $w$ to that sum. The same count applies.

For a tail of length $t\equiv1\bmod4$, $t\ge5$, there is no way to choose the other exponent $r<t$ and the orientation of its pair to make $w=1\bmod16$. Indeed $u_j\equiv1-4j\bmod16$ for $j\ge2$ by the recurrence. The ordered difference $2^{t-r}u_r-u_t$ is one of $5,7,11,3\bmod16$ according as $t-r$ is $1,2,3$ or larger. With either sign there is a first additional set bit $1\le v\le3$. The displayed coefficient has degree $t-v$. This excludes bitwise linear recovery already at five and gives degree at least $k-6$ by the largest such tail for all $k\ge5$.

For consecutive marks, $w=2u_{t-1}-u_t$ is one modulo four at $t\ge3$, and five modulo eight at odd $t\ge5$. Taking $v=2$ proves degree at least $k-2$ for odd $k\ge5$, at least $k-3$ for even $k\ge6$. The upper bound in both directions is $k-2$ for $k\ge5$. Indeed the highest variable in a triangular bit occurs just linearly. Only the top output could have degree $k-1$, and the $v=1$ test annihilates its only possible term of that degree. The exact degrees in either direction at lengths one through twelve are
\[
              1,1,1,1,3,3,5,5,7,7,9,10 .
\]

## Precision and two kinds of lost names

The minimum circular spacing $2^{-k}$ is maximal among $2^k$ messages. Bounded absolute error in the calibrated log is tolerable exactly below $2^{-k-1}$. This includes reference errors. A tie at the midpoint can erase **all** the signs at once. Complementing the input sends numerator $y$ to $S-y$ for the odd sum $S$ of the coefficients. The congruence $2y=S-1\bmod 2^k$ has two solutions. These are exactly the two directed steps $y\mapsto y+1$ that complement every bit of the schedule.

* A common unknown half turn on both the walk and the reference identifies $X$ with $-X$. Exactly $2^{k-1}+1$ answers survive. One reliable sign distinguishing the two orientations where needed suffices for $k>1$.
* Permit an undisclosed transposition of the final **pair of marks** with any other pair, including no change. The reference stays fixed. The $k$ decoded values by label are still known. The possible chronological words consist of the decoded one and a distinct transposition for each position opposite to the last sign. The largest fibre has size $k$. A disclosed transposition index suffices, so the exact worst extra cost is $\lceil\log_2 k\rceil$ fixed bits.

These are two different experiments on supplied paths. A blind change of labels, a physical edit of a step and an unknown gain error have different consequences. The precision result concerns the observed multiplier. It makes no claim that implementing the marks or measuring the log has constant physical cost.
